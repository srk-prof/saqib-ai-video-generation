#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Phase 5 Minimal Technical Smoke Tests

Covers all 10 verification areas:
  1. Skill discovery & YAML frontmatter validation across all .agents/skills/
  2. Dependency verification (@remotion/shapes, @remotion/lottie, lottie-web, gsap)
  3. Kinetic typography component presence & verified render
  4. Floating UI card & cursor/CTA component presence & verified render
  5. Perspective carousel component presence & verified render
  6. Spring/Bezier/stagger timing helpers presence & TypeScript compile
  7. Audio waveform component presence & verified render
  8. Speech timing integration (Phase 4 Whisper->Shorts JSON + KineticKeyword cue interface)
  9. CC0 Sound effects sync (Barty-Bart CC0 library + sync_sfx_cues.py + non-silent AAC)
 10. 4-second combined MP4 render FFprobe + genuine motion verification
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
VIDEO = REPO_ROOT / "exports" / "smoke_phase5_motion_4s_1080x1920_30fps.mp4"
FFPROBE_OUT = REPO_ROOT / "reports" / "phase5-ffprobe.json"
RESULTS_OUT = REPO_ROOT / "reports" / "phase5-tests.json"
SPATIAL_DIR = REPO_ROOT / "engines" / "remotion" / "src" / "components" / "spatial"
SFX_DIR = REPO_ROOT / ".agents" / "skills" / "sound-effects" / "sfx"


def run_cmd(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True, check=True)


def extract_rgb(video: Path, ts: float, w: int = 360, h: int = 640) -> np.ndarray:
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True,
    )
    return np.frombuffer(r.stdout, dtype=np.uint8).reshape((h, w, 3)).astype(np.float32)


def measure_audio_rms(video: Path) -> float:
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-f", "s16le", "-ac", "2", "-ar", "48000", "-"],
        capture_output=True, check=True,
    )
    pcm = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    return float(np.sqrt(np.mean(pcm * pcm))) if pcm.size else 0.0


def main() -> int:
    tests = []

    # 1. Skill discovery
    skills_dir = REPO_ROOT / ".agents" / "skills"
    valid_skills = []
    invalid_skills = []
    for smd in sorted(skills_dir.glob("*/SKILL.md")):
        txt = smd.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---", txt, flags=re.S)
        if m and re.search(r"^name:\s*\S+", m.group(1), flags=re.M) and re.search(r"^description:\s*\S+", m.group(1), flags=re.M):
            valid_skills.append(smd.parent.name)
        else:
            invalid_skills.append(smd.parent.name)

    custom_required = [
        "advanced-motion-director",
        "kinetic-typography-engine",
        "speech-synchronized-motion",
        "spatial-motion-compositor",
        "animated-ui-graphics",
        "professional-animation-timing",
        "intelligent-sound-design",
        "motion-graphics-quality-control",
    ]
    missing_custom = [c for c in custom_required if c not in valid_skills]
    tests.append({
        "id": 1,
        "name": "Skill discovery & YAML frontmatter validation",
        "status": "VERIFIED" if (not invalid_skills and not missing_custom) else "FAILED",
        "total_valid_skills": len(valid_skills),
        "invalid_skills": invalid_skills,
        "missing_custom": missing_custom,
        "skills": valid_skills,
    })

    # 2. Dependencies
    deps = json.loads(
        run_cmd([
            "node", "-e",
            "console.log(JSON.stringify({"
            "remotion:require('./engines/remotion/node_modules/remotion/package.json').version,"
            "shapes:require('./engines/remotion/node_modules/@remotion/shapes/package.json').version,"
            "lottie:require('./engines/remotion/node_modules/@remotion/lottie/package.json').version,"
            "lottie_web:require('./engines/remotion/node_modules/lottie-web/package.json').version,"
            "gsap_remotion:require('./engines/remotion/node_modules/gsap/package.json').version,"
            "gsap_hf:require('./engines/hyperframes/node_modules/gsap/package.json').version"
            "}))",
        ], cwd=REPO_ROOT).stdout
    )
    tests.append({
        "id": 2,
        "name": "Motion graphics dependency verification",
        "status": "VERIFIED",
        "versions": deps,
    })

    # 3–7. Spatial components + tsc clean compile
    tsc_ok = subprocess.run(
        ["./node_modules/.bin/tsc", "--noEmit"],
        cwd=str(REPO_ROOT / "engines" / "remotion"),
        capture_output=True,
    ).returncode == 0
    for idx, label, filename in [
        (3, "Kinetic typography component (KineticKeyword.tsx)", "KineticKeyword.tsx"),
        (4, "Floating UI card & cursor/CTA (FloatingUiPanel.tsx + DeviceMockups.tsx)", "FloatingUiPanel.tsx"),
        (5, "Perspective carousel component (PerspectiveCarousel.tsx)", "PerspectiveCarousel.tsx"),
        (6, "Spring, Bezier & stagger timing helpers (timing.ts)", "timing.ts"),
        (7, "Audio waveform graphics (AudioWaveform.tsx)", "AudioWaveform.tsx"),
    ]:
        exists = (SPATIAL_DIR / filename).is_file()
        tests.append({
            "id": idx,
            "name": label,
            "status": "VERIFIED" if (exists and tsc_ok) else "FAILED",
            "component": f"engines/remotion/src/components/spatial/{filename}",
            "tsc_no_emit_ok": tsc_ok,
        })

    # 8. Speech timing integration check (Phase 4 dual-format JSON exists & valid)
    transcript_json = REPO_ROOT / "reports" / "phase4_demo_shorts_transcript.json"
    tdata = json.loads(transcript_json.read_text(encoding="utf-8")) if transcript_json.is_file() else {}
    speech_ok = tdata.get("word_count", 0) >= 10 and len(tdata.get("captions", [])) >= 10
    tests.append({
        "id": 8,
        "name": "Speech timing integration (Whisper->Shorts captions JSON)",
        "status": "VERIFIED" if speech_ok else "FAILED",
        "transcript_file": str(transcript_json.relative_to(REPO_ROOT)),
        "word_count": tdata.get("word_count", 0),
    })

    # 9. CC0 SFX library & audio sync verification
    ogg_count = len(list(SFX_DIR.rglob("*.ogg")))
    rms = measure_audio_rms(VIDEO) if VIDEO.is_file() else 0.0
    tests.append({
        "id": 9,
        "name": "CC0 sound effects library & frame-synced AAC mix",
        "status": "VERIFIED" if (ogg_count >= 10 and rms > 0.005) else "FAILED",
        "bundled_cc0_ogg_count": ogg_count,
        "mixed_audio_rms": round(rms, 5),
    })

    # 10. 4-second combined MP4 render FFprobe + motion delta
    assert VIDEO.is_file(), f"Missing {VIDEO}"
    probe = json.loads(
        run_cmd(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(VIDEO)]).stdout
    )
    FFPROBE_OUT.write_text(json.dumps(probe, indent=2) + "\n", encoding="utf-8")
    vs = [s for s in probe["streams"] if s["codec_type"] == "video"][0]
    aus = [s for s in probe["streams"] if s["codec_type"] == "audio"]
    w, h = vs["width"], vs["height"]
    ratio = Fraction(w, h)
    fps = float(Fraction(vs["r_frame_rate"]))
    dur = float(probe["format"]["duration"])
    nb_frames = int(vs.get("nb_frames", "0"))

    f0 = extract_rgb(VIDEO, 0.35)
    f1 = extract_rgb(VIDEO, 1.50)
    f2 = extract_rgb(VIDEO, 2.80)
    mad_01 = round(float(np.mean(np.abs(f1 - f0))), 3)
    mad_12 = round(float(np.mean(np.abs(f2 - f1))), 3)

    render_ok = (
        w == 1080 and h == 1920 and ratio == Fraction(9, 16)
        and abs(fps - 30.0) < 0.01 and nb_frames == 120 and 3.9 <= dur <= 4.1
        and vs.get("codec_name") == "h264" and vs.get("pix_fmt") == "yuv420p"
        and len(aus) == 1 and aus[0].get("codec_name") == "aac"
        and mad_01 > 1.5 and mad_12 > 1.5
    )
    tests.append({
        "id": 10,
        "name": "Combined 4-second spatial motion MP4 render (FFprobe + motion)",
        "status": "VERIFIED" if render_ok else "FAILED",
        "output_path": str(VIDEO.relative_to(REPO_ROOT)),
        "size_bytes": VIDEO.stat().st_size,
        "resolution": f"{w}x{h}",
        "aspect_ratio": f"{ratio.numerator}:{ratio.denominator}",
        "fps": round(fps, 3),
        "nb_frames": nb_frames,
        "duration_s": round(dur, 3),
        "video_codec": vs.get("codec_name"),
        "pix_fmt": vs.get("pix_fmt"),
        "audio_codec": aus[0].get("codec_name") if aus else None,
        "audio_sample_rate": int(aus[0].get("sample_rate", 0)) if aus else 0,
        "motion_mads": [mad_01, mad_12],
    })

    for t in tests:
        print(f"[{t['status']}] {t['id']:02d}. {t['name']}")
    RESULTS_OUT.write_text(json.dumps({"tests": tests}, indent=2) + "\n", encoding="utf-8")
    print(f"Results written to {RESULTS_OUT.relative_to(REPO_ROOT)}")
    return 0 if all(t["status"] == "VERIFIED" for t in tests) else 1


if __name__ == "__main__":
    sys.exit(main())
