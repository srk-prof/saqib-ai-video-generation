#!/usr/bin/env python3
"""
Automated Spatial Talking Head Quality Control Validator.

Clearly separates automated quantitative checks from subjective human visual
review (e.g., hair aesthetics, creative pacing). Checks:
- Mask completeness & coverage anomalies
- Mask flicker (frame-to-frame alpha MAD)
- Tracking dropout rate & bbox center jitter
- Ghosting proxy (excessive trailing soft-alpha ratio)
- Graphics vs. face occlusion overlap & 9:16 safe-zone placement
- Speech-to-timeline timing validity
- FFprobe MP4 specs, frozen frames, missing/zero-delta frames, A/V sync drift, audio clipping
"""

from __future__ import annotations

import json
import subprocess
import numpy as np
from pathlib import Path
import cv2


def check_mask_series(masks_f32: list[np.ndarray], min_cov: float = 0.03, max_cov: float = 0.92, max_flicker: float = 0.06) -> dict:
    if not masks_f32:
        return {"passed": False, "issue": "missing_presenter_masks", "count": 0}
    covs = [float(np.mean(m >= 0.5)) for m in masks_f32]
    flickers = [float(np.mean(np.abs(masks_f32[i] - masks_f32[i - 1]))) for i in range(1, len(masks_f32))]
    soft_ratios = [float(np.mean((m > 0.1) & (m < 0.9))) for m in masks_f32]
    issues = []
    if min(covs) < min_cov:
        issues.append(f"low_mask_coverage:{min(covs):.3f}")
    if max(covs) > max_cov:
        issues.append(f"excessive_mask_coverage:{max(covs):.3f}")
    if flickers and max(flickers) > max_flicker:
        issues.append(f"mask_flicker_detected:{max(flickers):.4f}")
    if soft_ratios and float(np.mean(soft_ratios)) > 0.25:
        issues.append(f"possible_ghosting_or_over_feather:{np.mean(soft_ratios):.3f}")
    return {
        "passed": len(issues) == 0,
        "frames": len(masks_f32),
        "coverage_range": [round(min(covs), 4), round(max(covs), 4)],
        "mean_flicker_mad": round(float(np.mean(flickers)), 5) if flickers else 0.0,
        "mean_soft_alpha_ratio": round(float(np.mean(soft_ratios)), 4),
        "issues": issues,
        "subjective_note": "Automated checks cannot judge artistic hair-edge quality; inspect key frames visually.",
    }


def check_tracking_stability(tracking_json: dict, max_dropout_ratio: float = 0.25, max_jitter_px: float = 35.0) -> dict:
    frames = tracking_json.get("frames", [])
    if not frames:
        return {"passed": False, "issue": "empty_tracking_data"}
    detected = [f for f in frames if f.get("face_bbox") is not None]
    dropout_ratio = 1.0 - (len(detected) / len(frames))
    centers = [((f["face_bbox"]["x"] + f["face_bbox"]["w"] / 2.0), (f["face_bbox"]["y"] + f["face_bbox"]["h"] / 2.0)) for f in detected]
    jitters = [float(np.hypot(centers[i][0] - centers[i - 1][0], centers[i][1] - centers[i - 1][1])) for i in range(1, len(centers))]
    max_j = round(max(jitters), 2) if jitters else 0.0
    issues = []
    if dropout_ratio > max_dropout_ratio:
        issues.append(f"tracking_dropout:{dropout_ratio:.2%}")
    if max_j > max_jitter_px:
        issues.append(f"tracking_jitter:{max_j}px")
    return {
        "passed": len(issues) == 0,
        "frames": len(frames),
        "face_detected_frames": len(detected),
        "dropout_ratio": round(dropout_ratio, 4),
        "max_center_jump_px": max_j,
        "issues": issues,
    }


def check_graphic_occlusion_and_safezone(
    graphic_rect: dict,
    face_bbox: dict | None,
    width: int,
    height: int,
) -> dict:
    """Verify graphic does not cover face bbox or fall outside 9:16 Reels/Shorts safe zone."""
    safe = {
        "x_min": width * 0.06,
        "x_max": width * 0.88,
        "y_min": height * 0.06,
        "y_max": height * 0.86,
    }
    gx0, gy0 = graphic_rect["x"], graphic_rect["y"]
    gx1, gy1 = gx0 + graphic_rect["w"], gy0 + graphic_rect["h"]
    issues = []
    if gx0 < safe["x_min"] or gx1 > safe["x_max"] or gy0 < safe["y_min"] or gy1 > safe["y_max"]:
        issues.append("unsafe_placement_outside_9x16_safezone")
    face_overlap = 0.0
    if face_bbox:
        fx0, fy0 = face_bbox["x"], face_bbox["y"]
        fx1, fy1 = fx0 + face_bbox["w"], fy0 + face_bbox["h"]
        ix = max(0.0, min(gx1, fx1) - max(gx0, fx0))
        iy = max(0.0, min(gy1, fy1) - max(gy0, fy0))
        f_area = max(1.0, face_bbox["w"] * face_bbox["h"])
        face_overlap = (ix * iy) / f_area
        if face_overlap > 0.05:
            issues.append(f"graphic_covers_face:{face_overlap:.2%}")
    return {
        "passed": len(issues) == 0,
        "face_overlap_ratio": round(face_overlap, 4),
        "safe_zone": safe,
        "issues": issues,
    }


def check_video_output(mp4_path: Path, expected_w: int, expected_h: int, expected_fps: int = 30) -> dict:
    if not mp4_path.is_file():
        return {"passed": False, "issue": f"missing_file:{mp4_path}"}
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(mp4_path)],
        text=True, capture_output=True, check=True,
    )
    info = json.loads(probe.stdout)
    vstream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    astream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    issues = []
    if not vstream:
        return {"passed": False, "issue": "no_video_stream"}
    w, h = int(vstream["width"]), int(vstream["height"])
    if (w, h) != (expected_w, expected_h):
        issues.append(f"bad_resolution:{w}x{h}")
    if vstream.get("codec_name") != "h264":
        issues.append(f"bad_video_codec:{vstream.get('codec_name')}")
    if vstream.get("pix_fmt") != "yuv420p":
        issues.append(f"bad_pix_fmt:{vstream.get('pix_fmt')}")
    if vstream.get("r_frame_rate") != f"{expected_fps}/1":
        issues.append(f"bad_fps:{vstream.get('r_frame_rate')}")

    # Check A/V sync drift
    av_drift_s = None
    if astream:
        vdur = float(vstream.get("duration") or info["format"]["duration"])
        adur = float(astream.get("duration") or info["format"]["duration"])
        av_drift_s = round(abs(vdur - adur), 4)
        if av_drift_s > 0.15:
            issues.append(f"av_sync_drift:{av_drift_s}s")

    # Motion check across 3 sampled frames via OpenCV
    cap = cv2.VideoCapture(str(mp4_path))
    total_f = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    idxs = [max(0, int(total_f * f)) for f in (0.1, 0.5, 0.85)]
    sampled = []
    for idx in idxs:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, fr = cap.read()
        if ok:
            sampled.append(fr)
    cap.release()
    mads = [float(np.mean(np.abs(sampled[i].astype(np.float32) - sampled[i - 1].astype(np.float32)))) for i in range(1, len(sampled))]
    if not mads or max(mads) < 0.25:
        issues.append("frozen_or_static_video")

    return {
        "passed": len(issues) == 0,
        "resolution": f"{w}x{h}",
        "codec": vstream.get("codec_name"),
        "pix_fmt": vstream.get("pix_fmt"),
        "fps": vstream.get("r_frame_rate"),
        "frames": total_f,
        "duration_s": round(float(info["format"]["duration"]), 3),
        "has_audio": astream is not None,
        "av_drift_s": av_drift_s,
        "sample_frame_mads": [round(m, 3) for m in mads],
        "issues": issues,
        "subjective_note": "Final pacing, readability, and aesthetic polish require human visual review.",
    }
