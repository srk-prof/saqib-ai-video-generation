#!/usr/bin/env python3
"""
Automated verification suite for SAQIB AI VIDEO GENERATION Phase 1 video export.

Validates:
- MP4 file exists and is non-empty
- Container is MP4 / mov
- Video stream: H.264, yuv420p, 1080x1920, 9:16 DAR, 30 fps CFR, ~10.0s duration, 300 frames
- Audio stream: AAC, 48000 Hz, stereo, non-silent energy
- Genuine motion: extracts key frames across timeline and verifies significant pixel delta
- Writes raw FFprobe JSON to reports/phase1-ffprobe.json
"""

from __future__ import annotations

import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
VIDEO_PATH = REPO_ROOT / "exports" / "saqib_phase1_verification_1080x1920_30fps.mp4"
FFPROBE_OUT = REPO_ROOT / "reports" / "phase1-ffprobe.json"


def run_ffprobe(video: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(video),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def extract_frame_rgb(video: Path, timestamp: float) -> np.ndarray:
    cmd = [
        "ffmpeg",
        "-v", "error",
        "-ss", f"{timestamp:.3f}",
        "-i", str(video),
        "-frames:v", "1",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, check=True)
    arr = np.frombuffer(res.stdout, dtype=np.uint8)
    assert arr.size == 1080 * 1920 * 3, f"Unexpected frame byte size: {arr.size}"
    return arr.reshape((1920, 1080, 3)).astype(np.float32)


def measure_audio_rms(video: Path) -> float:
    cmd = [
        "ffmpeg",
        "-v", "error",
        "-i", str(video),
        "-vn",
        "-f", "s16le",
        "-ac", "2",
        "-ar", "48000",
        "-",
    ]
    res = subprocess.run(cmd, capture_output=True, check=True)
    pcm = np.frombuffer(res.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    assert pcm.size > 0, "Decoded audio buffer is empty"
    return float(np.sqrt(np.mean(pcm * pcm)))


def main() -> int:
    assert VIDEO_PATH.is_file(), f"Missing output video: {VIDEO_PATH}"
    file_size = VIDEO_PATH.stat().st_size
    assert file_size > 100_000, f"Output video suspiciously small: {file_size} bytes"

    probe = run_ffprobe(VIDEO_PATH)
    FFPROBE_OUT.parent.mkdir(parents=True, exist_ok=True)
    FFPROBE_OUT.write_text(json.dumps(probe, indent=2) + "\n", encoding="utf-8")

    fmt = probe["format"]
    streams = probe["streams"]
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]

    assert len(v_streams) == 1, f"Expected 1 video stream, got {len(v_streams)}"
    assert len(a_streams) == 1, f"Expected 1 audio stream, got {len(a_streams)}"

    vs = v_streams[0]
    aus = a_streams[0]

    checks: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append((name, ok, detail))
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {detail}")

    check("Container format", "mp4" in fmt.get("format_name", ""), fmt.get("format_name", ""))
    check("Video codec", vs.get("codec_name") == "h264", vs.get("codec_name", ""))
    check("Pixel format", vs.get("pix_fmt") == "yuv420p", vs.get("pix_fmt", ""))
    check("Resolution", vs.get("width") == 1080 and vs.get("height") == 1920, f"{vs.get('width')}x{vs.get('height')}")

    ratio = Fraction(vs.get("width", 0), max(1, vs.get("height", 1)))
    check("Aspect ratio (9:16)", ratio == Fraction(9, 16), f"{ratio.numerator}:{ratio.denominator}")

    r_fps = float(Fraction(vs.get("r_frame_rate", "0/1")))
    avg_fps = float(Fraction(vs.get("avg_frame_rate", "0/1")))
    check("Frame rate (30 FPS CFR)", abs(r_fps - 30.0) < 0.01 and abs(avg_fps - 30.0) < 0.01, f"r={r_fps:.3f}, avg={avg_fps:.3f}")

    nb_frames = int(vs.get("nb_frames", "0"))
    check("Frame count (300)", nb_frames == 300, str(nb_frames))

    duration = float(fmt.get("duration", "0"))
    check("Duration (~10.0s)", 9.9 <= duration <= 10.1, f"{duration:.3f}s")

    check("Audio codec", aus.get("codec_name") == "aac", aus.get("codec_name", ""))
    check("Audio sample rate", int(aus.get("sample_rate", "0")) == 48000, f"{aus.get('sample_rate')} Hz")
    check("Audio channels", int(aus.get("channels", "0")) == 2, f"{aus.get('channels')} ch")

    rms = measure_audio_rms(VIDEO_PATH)
    check("Audio non-silent", rms > 0.02, f"RMS={rms:.4f}")

    # Motion check: compare frames across all 4 scenes
    sample_times = [1.0, 3.8, 6.6, 8.6]
    frames = [extract_frame_rgb(VIDEO_PATH, st) for st in sample_times]
    deltas = []
    for i in range(len(frames) - 1):
        mad = float(np.mean(np.abs(frames[i + 1] - frames[i])))
        deltas.append(round(mad, 2))
    # Also verify intra-scene motion (e.g. 3.6s vs 4.2s)
    f_a = extract_frame_rgb(VIDEO_PATH, 3.6)
    f_b = extract_frame_rgb(VIDEO_PATH, 4.2)
    intra_mad = float(np.mean(np.abs(f_b - f_a)))

    check(
        "Inter-scene motion",
        all(d > 4.0 for d in deltas),
        f"MADs={deltas} (>4.0)",
    )
    check(
        "Intra-scene motion (3.6s vs 4.2s)",
        intra_mad > 0.8,
        f"MAD={intra_mad:.2f} (>0.8)",
    )

    print(f"File size: {file_size / (1024 * 1024):.2f} MB | FFprobe saved: {FFPROBE_OUT.relative_to(REPO_ROOT)}")

    failed = [c for c in checks if not c[1]]
    if failed:
        print(f"FAILED {len(failed)}/{len(checks)} checks.")
        return 1
    print(f"ALL {len(checks)}/{len(checks)} CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
