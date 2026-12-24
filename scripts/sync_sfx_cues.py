#!/usr/bin/env python3
"""
Frame-accurate CC0 SFX synchronization mixer for SAQIB AI VIDEO GENERATION 1.0.

Places CC0 .ogg sound effects from .agents/skills/sound-effects/sfx/ at exact
timestamps defined in a JSON cue list and muxes them cleanly into a target MP4
(AAC 48 kHz stereo, stream-copying the video track).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SFX_ROOT = REPO_ROOT / ".agents" / "skills" / "sound-effects" / "sfx"


def resolve_sfx(cue: dict) -> Path:
    if cue.get("file"):
        p = Path(cue["file"])
        return p if p.is_absolute() else (SFX_ROOT / p)
    cat = cue.get("category", "pop")
    matches = sorted((SFX_ROOT / cat).glob("*.ogg"))
    if not matches:
        raise FileNotFoundError(f"No CC0 .ogg SFX found for category '{cat}' under {SFX_ROOT}")
    idx = int(cue.get("variant", 0)) % len(matches)
    return matches[idx]


def main() -> int:
    p = argparse.ArgumentParser(description="Mix CC0 SFX cues onto an MP4 video at frame-accurate timestamps")
    p.add_argument("video", help="Input MP4 video path")
    p.add_argument("--cues", required=True, help="JSON file containing duration_s and cues[]")
    p.add_argument("-o", "--output", required=True, help="Output MP4 path with synced AAC audio")
    args = p.parse_args()

    video = Path(args.video)
    cue_data = json.loads(Path(args.cues).read_text(encoding="utf-8"))
    duration_s = float(cue_data.get("duration_s", 4.0))
    cues = cue_data.get("cues") or []
    if not cues:
        print("ERROR: cue list is empty", file=sys.stderr)
        return 1

    inputs = ["-i", str(video)]
    filters = []
    mix_labels = []
    for i, cue in enumerate(cues):
        sfx_path = resolve_sfx(cue)
        if not sfx_path.is_file():
            raise FileNotFoundError(f"SFX file missing: {sfx_path}")
        delay_ms = max(0, int(round(float(cue["at_seconds"]) * 1000.0)))
        gain_db = float(cue.get("gain_db", -6.0))
        inputs.extend(["-i", str(sfx_path)])
        filters.append(
            f"[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"volume={gain_db}dB,adelay={delay_ms}|{delay_ms}[s{i}]"
        )
        mix_labels.append(f"[s{i}]")

    filters.append(
        f"{''.join(mix_labels)}amix=inputs={len(cues)}:normalize=0,"
        f"apad=whole_dur={duration_s},atrim=0:{duration_s},alimiter=limit=0.92[aout]"
    )

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        "-t", f"{duration_s:.3f}",
        str(out_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stderr, file=sys.stderr)
        return res.returncode

    print(f"Synced {len(cues)} CC0 SFX cue(s) -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
