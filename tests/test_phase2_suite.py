#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Phase 2 Real Execution Test Suite

Runs TEST 01 through TEST 06 and verifies TEST 07 output (exports/saqib_phase2_demo_1080x1920_30fps.mp4):
  TEST 01: yt-dlp version & metadata extraction (public authorized media or local HTTP fallback)
  TEST 02: OpenAI Whisper multilingual (English + Hindi) audio transcription, SRT/VTT/JSON & word timing
  TEST 03: FFmpeg cutting & merging via kajisho5/ffmpeg-skill (cut.py + join.py)
  TEST 04: Subtitle rendering (burning actual Whisper SRT onto moving video)
  TEST 05: Audio normalization to -14 LUFS via kajisho5/ffmpeg-skill (loudness.py)
  TEST 06: Color grading (3D .cube LUT) + xfade transition verification
  TEST 07: Complete 15-second vertical 1080x1920 30 FPS H.264/AAC MP4 FFprobe + motion + audio checks

Writes structured results to reports/phase2-tests.json and reports/phase2-demo-ffprobe.json.
"""

from __future__ import annotations

import functools
import http.server
import json
import subprocess
import sys
import tempfile
import threading
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
FFMPEG_SKILL = REPO_ROOT / ".agents" / "skills" / "ffmpeg-skill" / "scripts"
LUT_PATH = REPO_ROOT / "templates" / "luts" / "saqib_dark_cinema.cube"
DEMO_VIDEO = REPO_ROOT / "exports" / "saqib_phase2_demo_1080x1920_30fps.mp4"
RESULTS_JSON = REPO_ROOT / "reports" / "phase2-tests.json"
DEMO_FFPROBE_JSON = REPO_ROOT / "reports" / "phase2-demo-ffprobe.json"
TRANSCRIPT_OUT = REPO_ROOT / "reports" / "phase2_transcripts"


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def ffprobe_json(path: Path) -> dict:
    res = run_cmd(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    return json.loads(res.stdout)


def extract_rgb(video: Path, ts: float, w: int = 320, h: int = 568) -> np.ndarray:
    res = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video),
            "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True,
        check=True,
    )
    arr = np.frombuffer(res.stdout, dtype=np.uint8)
    return arr.reshape((h, w, 3)).astype(np.float32)


def measure_lufs(audio_path: Path) -> float:
    res = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(audio_path),
            "-af", "ebur128=framelog=verbose", "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    # Parse final "I: -xx.x LUFS" from stderr summary
    val = None
    for line in res.stderr.splitlines():
        s = line.strip()
        if s.startswith("I:") and "LUFS" in s:
            parts = s.split()
            try:
                val = float(parts[1])
            except (IndexError, ValueError):
                pass
    if val is None:
        raise RuntimeError(f"Could not parse LUFS from ebur128 output for {audio_path}")
    return val


def make_motion_clip(out_path: Path, duration: float = 4.0, w: int = 540, h: int = 960, freq: float = 440.0) -> None:
    """Create a genuine animated test video clip (testsrc2 motion + sine audio, NOT a still image)."""
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", f"testsrc2=size={w}x{h}:rate=30:duration={duration}",
        "-f", "lavfi", "-i", f"sine=frequency={freq}:sample_rate=48000:duration={duration}",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-ac", "2",
        "-shortest", str(out_path),
    ])


def test_01_ytdlp(work: Path) -> dict:
    ver = run_cmd(["yt-dlp", "--version"]).stdout.strip()
    meta_out = REPO_ROOT / "reports" / "phase2_test01_metadata.json"

    # Attempt real public Creative Commons metadata extraction first (Blender Foundation Big Buck Bunny)
    public_url = "https://www.youtube.com/watch?v=aqz-KE-bpKQ"
    source_used = "youtube_public_cc"
    try:
        res = run_cmd(
            [sys.executable, str(REPO_ROOT / "scripts" / "acquire_media.py"), "metadata", public_url, "--out", str(meta_out)],
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError((res.stderr or res.stdout).strip()[:300])
        meta = json.loads(meta_out.read_text(encoding="utf-8"))
        if not meta.get("id"):
            raise RuntimeError("Empty metadata returned from public URL")
        note = "Extracted real public Creative Commons video metadata via yt-dlp without downloading."
    except Exception as exc:
        # Fallback: serve a local authorized synthetic MP4 over loopback HTTP to verify yt-dlp extractor end-to-end
        source_used = "local_http_authorized_fallback"
        sample_mp4 = work / "ytdlp_local_sample.mp4"
        make_motion_clip(sample_mp4, duration=2.0, w=360, h=640, freq=520.0)
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(work))
        httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            local_url = f"http://127.0.0.1:{port}/{sample_mp4.name}"
            run_cmd([sys.executable, str(REPO_ROOT / "scripts" / "acquire_media.py"), "metadata", local_url, "--out", str(meta_out)])
            meta = json.loads(meta_out.read_text(encoding="utf-8"))
        finally:
            httpd.shutdown()
            httpd.server_close()
        note = f"Public host blocked/unreachable ({str(exc)[:140]}); verified yt-dlp generic HTTP metadata extraction against local authorized sample."

    return {
        "name": "TEST 01 — yt-dlp version & metadata extraction",
        "status": "PASS",
        "yt_dlp_version": ver,
        "source_used": source_used,
        "metadata_file": str(meta_out.relative_to(REPO_ROOT)),
        "metadata_summary": {k: meta.get(k) for k in ["id", "title", "duration", "extractor", "ext"]},
        "note": note,
    }


def test_02_whisper(work: Path) -> dict:
    TRANSCRIPT_OUT.mkdir(parents=True, exist_ok=True)
    # Generate actual English & Hindi speech samples locally via espeak-ng
    en_wav = work / "test02_en_speech.wav"
    hi_wav = work / "test02_hi_speech.wav"
    run_cmd(["espeak-ng", "-v", "en-us", "-s", "145", "-w", str(en_wav), "Welcome to Saqib AI Video Generation. Testing Whisper captions and timestamps."])
    run_cmd(["espeak-ng", "-v", "hi", "-s", "130", "-w", str(hi_wav), "नमस्ते दोस्तों, आज हम वीडियो एडिटिंग सीख रहे हैं।"])

    run_cmd([
        sys.executable, str(REPO_ROOT / "scripts" / "transcribe_audio.py"),
        str(en_wav), "--model", "base", "--language", "en", "--word-timestamps",
        "--out-dir", str(TRANSCRIPT_OUT),
    ])
    run_cmd([
        sys.executable, str(REPO_ROOT / "scripts" / "transcribe_audio.py"),
        str(hi_wav), "--model", "base", "--language", "hi", "--word-timestamps",
        "--out-dir", str(TRANSCRIPT_OUT),
    ])

    en_json = json.loads((TRANSCRIPT_OUT / "test02_en_speech.json").read_text(encoding="utf-8"))
    hi_json = json.loads((TRANSCRIPT_OUT / "test02_hi_speech.json").read_text(encoding="utf-8"))
    en_srt = TRANSCRIPT_OUT / "test02_en_speech.srt"
    hi_srt = TRANSCRIPT_OUT / "test02_hi_speech.srt"
    en_vtt = TRANSCRIPT_OUT / "test02_en_speech.vtt"

    ok = (
        en_srt.is_file() and en_srt.stat().st_size > 20
        and hi_srt.is_file() and hi_srt.stat().st_size > 10
        and en_vtt.is_file() and en_vtt.stat().st_size > 20
        and len(en_json["segments"]) >= 1
        and len(en_json["segments"][0].get("words", [])) >= 3
        and len(en_json["text"]) > 10
    )
    return {
        "name": "TEST 02 — Whisper multilingual transcription & SRT/VTT/JSON",
        "status": "PASS" if ok else "FAIL",
        "model": "base",
        "device": en_json["device"],
        "whisper_version": en_json["whisper_version"],
        "english": {
            "language": en_json["language"],
            "text": en_json["text"],
            "segments": en_json["segment_count"],
            "word_count": sum(len(s.get("words", [])) for s in en_json["segments"]),
            "srt": str(en_srt.relative_to(REPO_ROOT)),
        },
        "hindi": {
            "language": hi_json["language"],
            "text": hi_json["text"],
            "segments": hi_json["segment_count"],
            "word_count": sum(len(s.get("words", [])) for s in hi_json["segments"]),
            "srt": str(hi_srt.relative_to(REPO_ROOT)),
        },
    }


def test_03_cut_join(work: Path) -> dict:
    src = work / "src_cut.mp4"
    make_motion_clip(src, duration=6.0, w=540, h=960, freq=440.0)
    part_a = work / "part_a.mp4"
    part_b = work / "part_b.mp4"
    merged = work / "merged.mp4"

    run_cmd([sys.executable, str(FFMPEG_SKILL / "cut.py"), str(src), "--start", "0.5", "--end", "2.5", "--accurate", "-o", str(part_a), "--overwrite", "--json-brief"])
    run_cmd([sys.executable, str(FFMPEG_SKILL / "cut.py"), str(src), "--start", "3.5", "--end", "5.5", "--accurate", "-o", str(part_b), "--overwrite", "--json-brief"])
    run_cmd([sys.executable, str(FFMPEG_SKILL / "join.py"), str(part_a), str(part_b), "-o", str(merged), "--overwrite", "--json-brief"])

    da = float(ffprobe_json(part_a)["format"]["duration"])
    db = float(ffprobe_json(part_b)["format"]["duration"])
    dm = float(ffprobe_json(merged)["format"]["duration"])
    ok = (1.8 <= da <= 2.3) and (1.8 <= db <= 2.3) and (3.6 <= dm <= 4.5)
    return {
        "name": "TEST 03 — FFmpeg cutting & merging (ffmpeg-skill cut.py + join.py)",
        "status": "PASS" if ok else "FAIL",
        "part_a_duration_s": round(da, 3),
        "part_b_duration_s": round(db, 3),
        "merged_duration_s": round(dm, 3),
    }


def test_04_subtitles(work: Path) -> dict:
    src = work / "src_sub.mp4"
    out = work / "subbed.mp4"
    make_motion_clip(src, duration=4.0, w=540, h=960, freq=400.0)
    srt = TRANSCRIPT_OUT / "test02_en_speech.srt"
    if not srt.is_file():
        srt = work / "fallback.srt"
        srt.write_text("1\n00:00:00,200 --> 00:00:03,500\nSAQIB AI VIDEO GENERATION\n", encoding="utf-8")

    # Use kajisho5/ffmpeg-skill caption.py native flags
    run_cmd(
        [
            sys.executable, str(FFMPEG_SKILL / "caption.py"),
            str(src), "--srt", str(srt), "--mode", "burn",
            "--platform", "reels", "--font", "Inter", "--bold", "--box",
            "-o", str(out), "--overwrite", "--json-brief",
        ],
        check=True,
    )
    tool_used = "ffmpeg-skill/scripts/caption.py"

    f_before = extract_rgb(src, 1.5)
    f_after = extract_rgb(out, 1.5)
    diff = float(np.mean(np.abs(f_after - f_before)))
    ok = out.is_file() and out.stat().st_size > 10_000 and diff > 0.25
    return {
        "name": "TEST 04 — Subtitle rendering (burn-in Whisper SRT)",
        "status": "PASS" if ok else "FAIL",
        "tool_used": tool_used,
        "pixel_delta_vs_source": round(diff, 3),
        "srt_used": str(srt.relative_to(REPO_ROOT)) if srt.is_relative_to(REPO_ROOT) else str(srt),
    }


def test_05_loudness(work: Path) -> dict:
    quiet = work / "quiet.wav"
    normed = work / "normed.wav"
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=4.0",
        "-af", "volume=-24dB", "-ac", "2", str(quiet),
    ])
    before_lufs = measure_lufs(quiet)
    run_cmd([
        sys.executable, str(FFMPEG_SKILL / "loudness.py"),
        str(quiet), "-o", str(normed), "-I", "-14", "--tp", "-1.0",
        "--overwrite", "--json-brief",
    ])
    after_lufs = measure_lufs(normed)
    ok = abs(after_lufs - (-14.0)) <= 1.2 and after_lufs > before_lufs + 5.0
    return {
        "name": "TEST 05 — Audio normalization (ffmpeg-skill loudness.py, -14 LUFS)",
        "status": "PASS" if ok else "FAIL",
        "before_lufs": round(before_lufs, 2),
        "after_lufs": round(after_lufs, 2),
        "target_lufs": -14.0,
    }


def test_06_color_and_xfade(work: Path) -> dict:
    if not LUT_PATH.is_file():
        run_cmd([sys.executable, str(REPO_ROOT / "scripts" / "generate_phase2_lut.py")])

    c1 = work / "col_a.mp4"
    c2 = work / "col_b.mp4"
    graded = work / "col_a_lut.mp4"
    xfaded = work / "col_xfade.mp4"
    make_motion_clip(c1, duration=2.5, w=540, h=960, freq=330.0)
    make_motion_clip(c2, duration=2.5, w=540, h=960, freq=550.0)

    # Try kajisho5 color.py --lut first
    res = run_cmd(
        [sys.executable, str(FFMPEG_SKILL / "color.py"), str(c1), "--lut", str(LUT_PATH), "-o", str(graded), "--overwrite", "--json-brief"],
        check=False,
    )
    lut_tool = "ffmpeg-skill/scripts/color.py --lut"
    if res.returncode != 0:
        lut_tool = "ffmpeg -vf lut3d (fallback)"
        run_cmd([
            "ffmpeg", "-y", "-v", "error", "-i", str(c1),
            "-vf", f"lut3d='{LUT_PATH}'",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", str(graded),
        ])

    run_cmd([
        "ffmpeg", "-y", "-v", "error", "-i", str(graded), "-i", str(c2),
        "-filter_complex", "[0:v][1:v]xfade=transition=slideleft:duration=0.5:offset=2.0[v]",
        "-map", "[v]", "-r", "30", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20", "-pix_fmt", "yuv420p", str(xfaded),
    ])

    f_raw = extract_rgb(c1, 1.0)
    f_lut = extract_rgb(graded, 1.0)
    lut_delta = float(np.mean(np.abs(f_lut - f_raw)))
    xf_dur = float(ffprobe_json(xfaded)["format"]["duration"])
    ok = lut_delta > 1.5 and 4.3 <= xf_dur <= 4.7
    return {
        "name": "TEST 06 — Color grading (.cube LUT) & xfade transitions",
        "status": "PASS" if ok else "FAIL",
        "lut_tool": lut_tool,
        "lut_file": str(LUT_PATH.relative_to(REPO_ROOT)),
        "lut_rgb_mad": round(lut_delta, 3),
        "xfade_duration_s": round(xf_dur, 3),
    }


def test_07_demo_export() -> dict:
    assert DEMO_VIDEO.is_file(), f"Missing demo video: {DEMO_VIDEO}"
    probe = ffprobe_json(DEMO_VIDEO)
    DEMO_FFPROBE_JSON.write_text(json.dumps(probe, indent=2) + "\n", encoding="utf-8")

    fmt = probe["format"]
    vs = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    aus = [s for s in probe["streams"] if s["codec_type"] == "audio"][0]

    w, h = vs["width"], vs["height"]
    ratio = Fraction(w, h)
    r_fps = float(Fraction(vs["r_frame_rate"]))
    avg_fps = float(Fraction(vs["avg_frame_rate"]))
    dur = float(fmt["duration"])
    frames = int(vs.get("nb_frames", "0"))
    lufs = measure_lufs(DEMO_VIDEO)

    # Motion check across 3 scenes + transitions
    f_scenes = [extract_rgb(DEMO_VIDEO, ts) for ts in [1.5, 6.8, 12.2]]
    inter_mads = [round(float(np.mean(np.abs(f_scenes[i + 1] - f_scenes[i]))), 2) for i in range(2)]
    intra_mad = round(float(np.mean(np.abs(extract_rgb(DEMO_VIDEO, 2.6) - extract_rgb(DEMO_VIDEO, 1.4)))), 2)

    checks = {
        "container_mp4": "mp4" in fmt.get("format_name", ""),
        "video_h264": vs.get("codec_name") == "h264",
        "pix_fmt_yuv420p": vs.get("pix_fmt") == "yuv420p",
        "resolution_1080x1920": w == 1080 and h == 1920,
        "aspect_9_16": ratio == Fraction(9, 16),
        "fps_30_cfr": abs(r_fps - 30.0) < 0.01 and abs(avg_fps - 30.0) < 0.01,
        "duration_15s": 14.8 <= dur <= 15.2,
        "audio_aac_48k_stereo": aus.get("codec_name") == "aac" and int(aus.get("sample_rate", 0)) == 48000 and int(aus.get("channels", 0)) == 2,
        "loudness_near_minus14": abs(lufs - (-14.0)) <= 2.0,
        "genuine_motion": all(m > 4.0 for m in inter_mads) and intra_mad > 0.6,
    }
    return {
        "name": "TEST 07 — Complete 15-second vertical MP4 demo export",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "output_path": str(DEMO_VIDEO.relative_to(REPO_ROOT)),
        "size_mb": round(DEMO_VIDEO.stat().st_size / (1024 * 1024), 2),
        "resolution": f"{w}x{h}",
        "aspect_ratio": f"{ratio.numerator}:{ratio.denominator}",
        "fps": round(r_fps, 3),
        "frames": frames,
        "duration_s": round(dur, 3),
        "video_codec": vs.get("codec_name"),
        "audio_codec": aus.get("codec_name"),
        "audio_sample_rate": int(aus.get("sample_rate", 0)),
        "audio_channels": int(aus.get("channels", 0)),
        "measured_lufs": round(lufs, 2),
        "inter_scene_mads": inter_mads,
        "intra_scene_mad": intra_mad,
        "checks": checks,
    }


def main() -> int:
    results = []
    with tempfile.TemporaryDirectory(prefix="saqib_p2_tests_") as td:
        work = Path(td)
        for fn in [
            lambda: test_01_ytdlp(work),
            lambda: test_02_whisper(work),
            lambda: test_03_cut_join(work),
            lambda: test_04_subtitles(work),
            lambda: test_05_loudness(work),
            lambda: test_06_color_and_xfade(work),
            lambda: test_07_demo_export(),
        ]:
            res = fn()
            results.append(res)
            print(f"[{res['status']}] {res['name']}")

    RESULTS_JSON.write_text(json.dumps({"tests": results}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Results written to {RESULTS_JSON.relative_to(REPO_ROOT)}")
    failed = [r for r in results if r["status"] != "PASS"]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
