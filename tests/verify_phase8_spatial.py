#!/usr/bin/env python3
"""
Phase 8 Minimal Technical Smoke Test Suite (TEST 01 – TEST 12).

Uses the local synthetic AI-generated studio presenter fixture
(tests/fixtures/synthetic_presenter.jpg) so human segmentation and landmark tests
run on a genuine human-containing portrait (face, hair, shoulders, gesturing hand).
No random web downloads, no reference analysis, no model training.
"""

from __future__ import annotations

import functools
import http.server
import json
import os
import resource
import shutil
import socketserver
import subprocess
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engines.spatial_talking_head.compositor import (
    LayerSpec,
    encode_alpha_webm,
    make_studio_background,
    render_9layer_frame,
)
from engines.spatial_talking_head.qc_validator import (
    check_graphic_occlusion_and_safezone,
    check_mask_series,
    check_tracking_stability,
    check_video_output,
)
from engines.spatial_talking_head.segmenter import PresenterSegmenter
from engines.spatial_talking_head.sound_design import measure_peak_dbfs, synthesize_sfx
from engines.spatial_talking_head.speech_to_graphics import transcript_to_timeline, validate_timeline
from engines.spatial_talking_head.temporal_stabilizer import StabilizerConfig, TemporalMaskStabilizer
from engines.spatial_talking_head.tracker import PresenterTracker, save_tracking_json

FIXTURE_IMG = ROOT / "tests" / "fixtures" / "synthetic_presenter.jpg"
WORK_DIR = ROOT / "reports" / "phase8_frames"
FINAL_MP4 = ROOT / "exports" / "smoke_phase8_spatial_3s_540x960_30fps.mp4"
REPORT_JSON = ROOT / "reports" / "phase8-tests.json"


def peak_rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


def start_static_server(directory: Path) -> tuple[socketserver.TCPServer, int]:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(directory))

    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def log_message(self, fmt, *args):
            pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def make_synthetic_audio(out_wav: Path, duration_s: float = 3.0) -> Path:
    """Create a 3.0s clean stereo 48kHz bed combining procedural SFX cues (zero copyrighted audio)."""
    tmp_w = WORK_DIR / "sfx_whoosh.wav"
    tmp_p = WORK_DIR / "sfx_pop.wav"
    tmp_i = WORK_DIR / "sfx_impact.wav"
    synthesize_sfx("whoosh", tmp_w)
    synthesize_sfx("pop", tmp_p)
    synthesize_sfx("impact", tmp_i)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "lavfi", "-i", f"aevalsrc=0.04*sin(2*PI*110*t)+0.025*sin(2*PI*220*t):s=48000:d={duration_s}",
        "-i", str(tmp_w),
        "-i", str(tmp_p),
        "-i", str(tmp_i),
        "-filter_complex",
        "[0:a]aformat=channel_layouts=stereo,volume=0.8[bed];"
        "[1:a]adelay=120|120[s1];"
        "[2:a]adelay=850|850[s2];"
        "[3:a]adelay=1950|1950[s3];"
        "[bed][s1][s2][s3]amix=inputs=4:normalize=0,loudnorm=I=-16:TP=-2.0:LRA=11,alimiter=limit=0.92[aout]",
        "-map", "[aout]", "-t", str(duration_s), "-ar", "48000", "-ac", "2", str(out_wav),
    ]
    subprocess.run(cmd, check=True)
    return out_wav


def main() -> int:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    FINAL_MP4.parent.mkdir(parents=True, exist_ok=True)
    assert FIXTURE_IMG.is_file(), f"Missing synthetic presenter fixture: {FIXTURE_IMG}"

    frame_full = cv2.imread(str(FIXTURE_IMG))
    assert frame_full is not None, "Failed to read synthetic_presenter.jpg"
    preview_w, preview_h = 540, 960
    frame_bgr = cv2.resize(frame_full, (preview_w, preview_h), interpolation=cv2.INTER_AREA)

    tests = []

    def rec(tid: str, name: str, passed: bool, status: str, evidence: dict) -> None:
        tests.append({"id": tid, "name": name, "passed": passed, "status": status, "evidence": evidence})
        print(f"[{tid}] {status}: {name}")

    # TEST 01: MediaPipe model initialization
    tracker = PresenterTracker()
    mp_seg = PresenterSegmenter(engine="mediapipe", max_side=540, confidence_threshold=0.5)
    t1_ok = len(tracker.loaded_models) == 4 and mp_seg._mp_segmenter is not None
    rec("TEST 01", "MediaPipe model initialization", t1_ok, "VERIFIED" if t1_ok else "FAILED", {
        "loaded_tracker_models": tracker.loaded_models,
        "segmenter_loaded": mp_seg._mp_segmenter is not None,
    })

    # TEST 02: OpenCV frame processing
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
    shifted = np.roll(gray, 4, axis=1)
    flow = cv2.calcOpticalFlowFarneback(gray[::2, ::2], shifted[::2, ::2], None, 0.5, 2, 11, 2, 5, 1.2, 0)
    t2_ok = flow.shape == (preview_h // 2, preview_w // 2, 2) and float(np.max(np.abs(flow))) > 0.5
    rec("TEST 02", "OpenCV frame processing & optical flow", t2_ok, "VERIFIED" if t2_ok else "FAILED", {
        "cv2_version": cv2.__version__,
        "frame_shape": list(frame_bgr.shape),
        "flow_shape": list(flow.shape),
        "max_flow_px": round(float(np.max(np.abs(flow))), 3),
    })

    # TEST 03 & TEST 04: ONNX Runtime CPU inference + Rembg background removal
    providers = ort.get_available_providers()
    rembg_seg = PresenterSegmenter(engine="rembg", rembg_model="u2netp", max_side=512, confidence_threshold=0.5)
    t0 = time.perf_counter()
    rembg_bgra, rembg_mask = rembg_seg.extract_foreground_bgra(frame_bgr)
    rembg_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    rembg_cov = round(float(np.mean(rembg_mask >= 0.5)), 4)
    cv2.imwrite(str(WORK_DIR / "presenter_rembg_cutout.png"), rembg_bgra)
    t3_ok = "CPUExecutionProvider" in providers and rembg_seg._rembg_session is not None and rembg_mask.shape == (preview_h, preview_w)
    rec("TEST 03", "ONNX Runtime CPU inference", t3_ok, "VERIFIED" if t3_ok else "FAILED", {
        "onnxruntime_version": ort.__version__,
        "providers": providers,
        "session_active": rembg_seg._rembg_session is not None,
        "inference_ms": rembg_ms,
    })
    t4_ok = 0.10 <= rembg_cov <= 0.85
    rec("TEST 04", "Rembg background removal (u2netp CPU)", t4_ok, "VERIFIED" if t4_ok else "FAILED", {
        "model": "u2netp",
        "foreground_coverage": rembg_cov,
        "perf": rembg_seg.perf_stats(),
        "output_png": "reports/phase8_frames/presenter_rembg_cutout.png",
    })

    # TEST 05: MediaPipe segmentation mask generation + cutout export
    mp_bgra, mp_mask = mp_seg.extract_foreground_bgra(frame_bgr)
    mp_cov = round(float(np.mean(mp_mask >= 0.5)), 4)
    cutout_png = WORK_DIR / "presenter_mediapipe_cutout.png"
    cv2.imwrite(str(cutout_png), mp_bgra)
    cv2.imwrite(str(WORK_DIR / "presenter_mediapipe_mask.png"), (mp_mask * 255).astype(np.uint8))
    t5_ok = 0.10 <= mp_cov <= 0.85 and cutout_png.is_file()
    rec("TEST 05", "Segmentation mask generation (MediaPipe)", t5_ok, "VERIFIED" if t5_ok else "FAILED", {
        "model": "selfie_segmenter.tflite",
        "foreground_coverage": mp_cov,
        "perf": mp_seg.perf_stats(),
        "output_png": "reports/phase8_frames/presenter_mediapipe_cutout.png",
    })

    # TEST 06: Temporal mask stabilization (synthetic flicker + scene-cut reset)
    stab = TemporalMaskStabilizer(StabilizerConfig(ema_alpha=0.55, use_optical_flow=True, flow_scale=0.5))
    rng = np.random.default_rng(7)
    stab_masks = []
    for i in range(12):
        if i == 8:
            # Inject hard scene cut (inverted luminance frame)
            fr = cv2.bitwise_not(frame_bgr)
        else:
            # Slight horizontal pan simulation
            M = np.float32([[1, 0, (i - 5) * 1.5], [0, 1, 0]])
            fr = cv2.warpAffine(frame_bgr, M, (preview_w, preview_h), borderMode=cv2.BORDER_REPLICATE)
        raw_m = mp_seg.predict_raw_mask(fr)
        # Add mild synthetic edge flicker to prove stabilization reduces jitter
        noisy = np.clip(raw_m + rng.normal(0.0, 0.04, raw_m.shape).astype(np.float32), 0.0, 1.0)
        sm, _ = stab.step(fr, noisy)
        stab_masks.append(sm)
    stab_sum = stab.summary()
    mask_qc = check_mask_series(stab_masks)
    t6_ok = stab_sum["scene_cuts_detected"] >= 1 and stab_sum["flicker_reduction_pct"] > 10.0 and mask_qc["passed"]
    rec("TEST 06", "Temporal mask stabilization & scene-cut reset", t6_ok, "VERIFIED" if t6_ok else "FAILED", {
        "stabilizer_summary": stab_sum,
        "mask_qc": mask_qc,
    })

    # TEST 07: Face, body pose & hand landmark detection across 6 slightly panned frames
    track_frames = []
    for i in range(6):
        M = np.float32([[1, 0, (i - 2) * 3.0], [0, 1, 0]])
        fr = cv2.warpAffine(frame_bgr, M, (preview_w, preview_h), borderMode=cv2.BORDER_REPLICATE)
        track_frames.append(tracker.process_frame(fr, i, i * (1000.0 / 30.0)))
    track_json_path = WORK_DIR / "tracking_phase8.json"
    save_tracking_json(track_frames, track_json_path, preview_w, preview_h, 30.0, tracker.loaded_models)
    track_qc = check_tracking_stability(json.loads(track_json_path.read_text(encoding="utf-8")))
    f0 = track_frames[2]
    t7_ok = (
        f0["face_bbox"] is not None
        and f0["face_landmarks_count"] >= 400
        and f0["pose_landmarks_count"] >= 30
        and f0["hands_detected"] >= 1
        and track_qc["passed"]
    )
    rec("TEST 07", "Face, pose & hand landmark detection", t7_ok, "VERIFIED" if t7_ok else "FAILED", {
        "sample_frame": f0,
        "tracking_qc": track_qc,
        "tracking_json": "reports/phase8_frames/tracking_phase8.json",
    })

    # TEST 08: Transparent foreground compositing (RGBA PNG seq -> VP9 yuva420p WebM)
    seq_dir = WORK_DIR / "alpha_seq"
    seq_dir.mkdir(parents=True, exist_ok=True)
    for i in range(6):
        cv2.imwrite(str(seq_dir / f"frame_{i:03d}.png"), mp_bgra)
    alpha_webm = WORK_DIR / "presenter_alpha_test.webm"
    encode_alpha_webm(str(seq_dir / "frame_%03d.png"), alpha_webm, fps=30)
    wp = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", str(alpha_webm)], text=True
    ))
    vs = next(s for s in wp["streams"] if s["codec_type"] == "video")
    alpha_mode = vs.get("tags", {}).get("alpha_mode")
    t8_ok = alpha_webm.is_file() and vs.get("codec_name") == "vp9" and (alpha_mode == "1" or "yuva" in str(vs.get("pix_fmt", "")))
    rec("TEST 08", "Transparent foreground compositing (VP9 alpha WebM)", t8_ok, "VERIFIED" if t8_ok else "FAILED", {
        "file": str(alpha_webm.relative_to(ROOT)),
        "size_bytes": alpha_webm.stat().st_size,
        "codec": vs.get("codec_name"),
        "pix_fmt": vs.get("pix_fmt"),
        "alpha_mode": alpha_mode,
    })

    # TEST 09: Foreground & background 9-layer graphic occlusion + safe-zone check
    l03 = np.zeros((preview_h, preview_w, 4), dtype=np.uint8)
    cv2.putText(l03, "BEHIND", (80, 420), cv2.FONT_HERSHEY_SIMPLEX, 3.0, (248, 189, 56, 255), 14, cv2.LINE_AA)
    l07 = np.zeros((preview_h, preview_w, 4), dtype=np.uint8)
    cv2.rectangle(l07, (110, 740), (430, 810), (241, 102, 99, 255), -1)
    cv2.putText(l07, "IN FRONT", (155, 788), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255, 255), 3, cv2.LINE_AA)
    comp_bg_only = render_9layer_frame({"L01_studio_bg": make_studio_background(preview_w, preview_h), "L03_bg_motion_graphics": l03}, LayerSpec(preview_w, preview_h))
    comp_9 = render_9layer_frame({"L01_studio_bg": make_studio_background(preview_w, preview_h), "L03_bg_motion_graphics": l03, "L05_presenter_bgra": mp_bgra, "L07_fg_motion_graphics": l07}, LayerSpec(preview_w, preview_h))
    cv2.imwrite(str(WORK_DIR / "composite_9layer_occlusion.png"), comp_9)
    # Presenter region occludes L03; L07 visibly sits in front of presenter
    fg_band_diff = float(np.mean(np.abs(comp_9[740:810, 110:430].astype(np.float32) - mp_bgra[740:810, 110:430, :3].astype(np.float32))))
    safe_qc = check_graphic_occlusion_and_safezone({"x": 110, "y": 740, "w": 320, "h": 70}, f0["face_bbox"], preview_w, preview_h)
    t9_ok = fg_band_diff > 20.0 and safe_qc["passed"]
    rec("TEST 09", "Foreground & background graphic occlusion", t9_ok, "VERIFIED" if t9_ok else "FAILED", {
        "fg_badge_delta_over_presenter": round(fg_band_diff, 2),
        "safe_zone_and_face_qc": safe_qc,
        "output_png": "reports/phase8_frames/composite_9layer_occlusion.png",
    })

    # TEST 10: Speech timestamp (Hindi/English/Hinglish) to visual timeline conversion
    sample_transcript = {
        "language": "hi-en",
        "segments": [
            {
                "start": 0.0, "end": 1.2,
                "text": "Ye AI video growth 300% badha sakta hai",
                "words": [
                    {"word": "Ye", "start": 0.0, "end": 0.2},
                    {"word": "AI", "start": 0.2, "end": 0.4},
                    {"word": "video", "start": 0.4, "end": 0.6},
                    {"word": "growth", "start": 0.6, "end": 0.8},
                    {"word": "300%", "start": 0.8, "end": 1.05},
                    {"word": "hai", "start": 1.05, "end": 1.2},
                ],
            },
            {
                "start": 1.2, "end": 2.3,
                "text": "Compare old editing vs Spatial 3D workflow",
                "words": [{"word": "Compare", "start": 1.2, "end": 1.5}, {"word": "Spatial", "start": 1.7, "end": 2.0}, {"word": "3D", "start": 2.0, "end": 2.3}],
            },
            {
                "start": 2.3, "end": 3.0,
                "text": "अभी फॉलो करें for more AI tips",
                "words": [{"word": "अभी", "start": 2.3, "end": 2.5}, {"word": "फॉलो", "start": 2.5, "end": 2.75}, {"word": "tips", "start": 2.75, "end": 3.0}],
            },
        ],
    }
    timeline = transcript_to_timeline(sample_transcript)
    tl_ok, tl_errs = validate_timeline(timeline)
    tl_path = WORK_DIR / "phase8_visual_timeline.json"
    tl_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    concepts = [s["visual_concept"] for s in timeline["scenes"]]
    t10_ok = tl_ok and concepts == ["data_metric", "comparison_carousel", "call_to_action"]
    rec("TEST 10", "Speech timestamp to graphics timeline (EN/HI/Hinglish)", t10_ok, "VERIFIED" if t10_ok else "FAILED", {
        "valid": tl_ok, "errors": tl_errs, "concepts": concepts,
        "language_hints": [s["language_hint"] for s in timeline["scenes"]],
        "timeline_json": "reports/phase8_frames/phase8_visual_timeline.json",
    })

    # TEST 11: 3D graphics + presenter layer integration via Remotion + @remotion/three (SwiftShader)
    httpd, port = start_static_server(WORK_DIR)
    presenter_url = f"http://127.0.0.1:{port}/presenter_mediapipe_cutout.png"
    raw_mp4 = WORK_DIR / "remotion_spatial_3s_raw.mp4"
    props = json.dumps({
        "presenterSrc": presenter_url,
        "headline": "SPATIAL AI",
        "eyebrow": "PHASE 8 ENGINE",
        "presenterLayout": "center",
    })
    t_r0 = time.perf_counter()
    rem_proc = subprocess.run(
        [
            "node_modules/.bin/remotion", "render",
            "src/index.ts", "Phase8SpatialTalkingHead", str(raw_mp4),
            "--props", props,
            "--gl=swangle", "--concurrency=1",
            "--codec=h264", "--pixel-format=yuv420p", "--crf=22",
            "--frames=0-89",
        ],
        cwd=ROOT / "engines" / "remotion",
        text=True, capture_output=True,
    )
    render_sec = round(time.perf_counter() - t_r0, 2)
    httpd.shutdown()
    t11_ok = rem_proc.returncode == 0 and raw_mp4.is_file() and raw_mp4.stat().st_size > 10000
    rec("TEST 11", "3D graphics & presenter layer integration (Remotion+Three.js)", t11_ok, "VERIFIED" if t11_ok else "FAILED", {
        "rc": rem_proc.returncode,
        "render_seconds": render_sec,
        "raw_mp4_bytes": raw_mp4.stat().st_size if raw_mp4.is_file() else 0,
        "stderr_tail": rem_proc.stderr[-500:] if not t11_ok else "",
    })

    # TEST 12: Final MP4 mux with procedural SFX bed + FFprobe + automated QC + snapshots
    audio_wav = WORK_DIR / "phase8_sfx_bed_3s.wav"
    make_synthetic_audio(audio_wav, duration_s=3.0)
    if t11_ok:
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(raw_mp4), "-i", str(audio_wav),
                "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", str(FINAL_MP4),
            ],
            check=True,
        )
    vid_qc = check_video_output(FINAL_MP4, preview_w, preview_h, expected_fps=30)
    aud_qc = measure_peak_dbfs(FINAL_MP4) if FINAL_MP4.is_file() else {"clipping_detected": True}
    # Extract 3 inspection frames
    for lbl, ts in [("f01_0p3s.png", "0.3"), ("f02_1p5s.png", "1.5"), ("f03_2p6s.png", "2.6")]:
        subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", ts, "-i", str(FINAL_MP4), "-frames:v", "1", str(WORK_DIR / lbl)],
            check=True,
        )
    t12_ok = vid_qc.get("passed", False) and not aud_qc.get("clipping_detected", True)
    rec("TEST 12", "Final MP4 rendering, audio safety & FFprobe QC", t12_ok, "VERIFIED" if t12_ok else "FAILED", {
        "final_mp4": str(FINAL_MP4.relative_to(ROOT)),
        "size_bytes": FINAL_MP4.stat().st_size if FINAL_MP4.is_file() else 0,
        "video_qc": vid_qc,
        "audio_qc": aud_qc,
    })

    tracker.close()
    mp_seg.close()

    overall = all(t["passed"] for t in tests)
    report = {
        "suite": "phase8_spatial_talking_head_smoke_tests",
        "overall_pass": overall,
        "passed_count": sum(1 for t in tests if t["passed"]),
        "total_tests": len(tests),
        "peak_rss_mb": peak_rss_mb(),
        "test_asset": "tests/fixtures/synthetic_presenter.jpg (synthetic AI-generated studio portrait)",
        "results": tests,
    }
    REPORT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nOVERALL: {'PASS' if overall else 'FAIL'} ({report['passed_count']}/{report['total_tests']}) | Peak RSS: {report['peak_rss_mb']} MB")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
