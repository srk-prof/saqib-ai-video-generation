#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Unified Final Quality Control CLI.

Performs automated technical validation on exported video deliverables:
- File integrity & FFprobe streams (codec, pix_fmt, resolution, FPS, duration)
- Audio sample rate, channels, clipping (astats peak dBFS), A/V sync drift
- Motion / unintended frozen-frame check (OpenCV sampled frame deltas)
- Optional subtitle timing check (SRT/JSON timeline monotonic order)
- Optional mask & tracking JSON stability checks (reusing Phase 8 qc_validator)

Always separates automated measurements from subjective creative quality review.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engines.spatial_talking_head.qc_validator import check_tracking_stability, check_video_output
from engines.spatial_talking_head.sound_design import measure_peak_dbfs
from engines.spatial_talking_head.speech_to_graphics import validate_timeline


def run_final_qc(
    video_path: Path,
    expected_w: int = 1080,
    expected_h: int = 1920,
    expected_fps: int = 30,
    timeline_json: Path | None = None,
    tracking_json: Path | None = None,
) -> dict:
    vqc = check_video_output(video_path, expected_w, expected_h, expected_fps=expected_fps)
    aqc = measure_peak_dbfs(video_path) if video_path.is_file() and vqc.get("has_audio") else None

    issues = list(vqc.get("issues", []))
    if aqc and aqc.get("clipping_detected"):
        issues.append(f"audio_clipping:{aqc.get('peak_dbfs')}dBFS")

    tl_qc = None
    if timeline_json and timeline_json.is_file():
        ok, errs = validate_timeline(json.loads(timeline_json.read_text(encoding="utf-8")))
        tl_qc = {"passed": ok, "errors": errs}
        if not ok:
            issues.extend([f"timeline:{e}" for e in errs])

    tr_qc = None
    if tracking_json and tracking_json.is_file():
        tr_qc = check_tracking_stability(json.loads(tracking_json.read_text(encoding="utf-8")))
        if not tr_qc.get("passed"):
            issues.extend([f"tracking:{i}" for i in tr_qc.get("issues", [])])

    return {
        "file": str(video_path),
        "automated_passed": len(issues) == 0,
        "issues": issues,
        "video": vqc,
        "audio": aqc,
        "timeline": tl_qc,
        "tracking": tr_qc,
        "subjective_review_checklist": [
            "Typography readability on mobile screen",
            "Creative pacing & hook strength",
            "Hair/edge mask aesthetics under real motion",
            "Sound design balance & emotional energy",
            "Safe-zone aesthetics & visual hierarchy",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Unified Final QC CLI for SAQIB AI VIDEO GENERATION")
    parser.add_argument("--video", "-v", required=True)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--timeline", help="Optional visual timeline JSON path")
    parser.add_argument("--tracking", help="Optional tracking metadata JSON path")
    parser.add_argument("--output", "-o", help="Optional JSON report output path")
    args = parser.parse_args()

    res = run_final_qc(
        Path(args.video),
        expected_w=args.width,
        expected_h=args.height,
        expected_fps=args.fps,
        timeline_json=Path(args.timeline) if args.timeline else None,
        tracking_json=Path(args.tracking) if args.tracking else None,
    )
    txt = json.dumps(res, indent=2, ensure_ascii=False)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(txt + "\n", encoding="utf-8")
    print(txt)
    return 0 if res["automated_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
