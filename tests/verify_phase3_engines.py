#!/usr/bin/env python3
"""
FFprobe and motion-delta verification for Phase 3 Remotion and HyperFrames
2-second smoke test MP4 renders.
"""

from __future__ import annotations

import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent

TARGETS = [
    (
        "remotion",
        REPO_ROOT / "exports" / "smoke_remotion_2s_1080x1920_30fps.mp4",
        REPO_ROOT / "reports" / "phase3-remotion-ffprobe.json",
    ),
    (
        "hyperframes",
        REPO_ROOT / "exports" / "smoke_hyperframes_2s_1080x1920_30fps.mp4",
        REPO_ROOT / "reports" / "phase3-hyperframes-ffprobe.json",
    ),
]


def ffprobe_json(video: Path) -> dict:
    res = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(video)],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def extract_rgb(video: Path, ts: float, w: int = 360, h: int = 640) -> np.ndarray:
    res = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video),
            "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(res.stdout, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)


def verify_one(name: str, video: Path, probe_out: Path) -> dict:
    assert video.is_file(), f"Missing {video}"
    probe = ffprobe_json(video)
    probe_out.parent.mkdir(parents=True, exist_ok=True)
    probe_out.write_text(json.dumps(probe, indent=2) + "\n", encoding="utf-8")

    fmt = probe["format"]
    vs = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    w, h = vs["width"], vs["height"]
    ratio = Fraction(w, h)
    r_fps = float(Fraction(vs["r_frame_rate"]))
    avg_fps = float(Fraction(vs["avg_frame_rate"]))
    dur = float(fmt["duration"])
    nb_frames = int(vs.get("nb_frames", "0"))

    f1 = extract_rgb(video, 0.25)
    f2 = extract_rgb(video, 1.00)
    f3 = extract_rgb(video, 1.65)
    mad_12 = round(float(np.mean(np.abs(f2 - f1))), 3)
    mad_23 = round(float(np.mean(np.abs(f3 - f2))), 3)
    max_d23 = round(float(np.max(np.abs(f3 - f2))), 1)

    checks = {
        "container_mp4": "mp4" in fmt.get("format_name", ""),
        "video_h264": vs.get("codec_name") == "h264",
        "pix_fmt_yuv420p": vs.get("pix_fmt") == "yuv420p",
        "resolution_1080x1920": w == 1080 and h == 1920,
        "aspect_9_16": ratio == Fraction(9, 16),
        "fps_30_cfr": abs(r_fps - 30.0) < 0.01 and abs(avg_fps - 30.0) < 0.01,
        "frames_60": nb_frames == 60,
        "duration_2s": 1.9 <= dur <= 2.1,
        "genuine_motion": mad_12 > 0.5 and mad_23 > 0.2 and max_d23 > 50.0,
    }
    ok = all(checks.values())
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {w}x{h} {r_fps:.0f}fps {nb_frames}f {dur:.3f}s {vs.get('codec_name')}/{vs.get('pix_fmt')} MADs=[{mad_12}, {mad_23}] max_d23={max_d23}")
    return {
        "engine": name,
        "status": "PASS" if ok else "FAIL",
        "output_path": str(video.relative_to(REPO_ROOT)),
        "ffprobe_json": str(probe_out.relative_to(REPO_ROOT)),
        "size_bytes": video.stat().st_size,
        "width": w,
        "height": h,
        "aspect_ratio": f"{ratio.numerator}:{ratio.denominator}",
        "fps": round(r_fps, 3),
        "nb_frames": nb_frames,
        "duration_s": round(dur, 3),
        "codec": vs.get("codec_name"),
        "pix_fmt": vs.get("pix_fmt"),
        "motion_mads": [mad_12, mad_23],
        "checks": checks,
    }


def main() -> int:
    results = [verify_one(name, path, out) for name, path, out in TARGETS]
    summary_path = REPO_ROOT / "reports" / "phase3-tests.json"
    summary_path.write_text(json.dumps({"results": results}, indent=2) + "\n", encoding="utf-8")
    return 0 if all(r["status"] == "PASS" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
