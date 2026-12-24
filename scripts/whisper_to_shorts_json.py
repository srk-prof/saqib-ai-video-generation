#!/usr/bin/env python3
"""
Adapter: Convert Phase 2 OpenAI Whisper JSON (scripts/transcribe_audio.py)
into Claude Shorts dual-format JSON ({segments[], captions[]}) for
snap_boundaries.py, segment scoring, and Remotion @remotion/captions.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def convert(whisper_data: dict) -> dict:
    raw_segments = whisper_data.get("segments") or []
    out_segments = []
    out_captions = []
    total_words = 0
    max_end = 0.0

    for seg in raw_segments:
        s_start = float(seg.get("start", 0.0))
        s_end = float(seg.get("end", s_start))
        max_end = max(max_end, s_end)
        words_out = []
        for idx, w in enumerate(seg.get("words") or []):
            w_text = str(w.get("word", "")).strip()
            if not w_text:
                continue
            w_start = float(w.get("start", s_start))
            w_end = float(w.get("end", w_start + 0.1))
            words_out.append({"word": w_text, "start": round(w_start, 3), "end": round(w_end, 3)})
            out_captions.append(
                {
                    "text": w_text if idx == 0 and not out_captions else f" {w_text}",
                    "startMs": int(round(w_start * 1000.0)),
                    "endMs": int(round(w_end * 1000.0)),
                }
            )
            total_words += 1
        out_segments.append(
            {
                "start": round(s_start, 3),
                "end": round(s_end, 3),
                "text": str(seg.get("text", "")).strip(),
                "words": words_out,
            }
        )

    return {
        "language": whisper_data.get("language", "en"),
        "source_engine": f"openai-whisper/{whisper_data.get('model', 'unknown')}",
        "duration": round(max_end, 3),
        "word_count": total_words,
        "segments": out_segments,
        "captions": out_captions,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="Convert OpenAI Whisper JSON to Claude Shorts dual-format JSON")
    p.add_argument("input", help="Path to OpenAI Whisper JSON transcript")
    p.add_argument("-o", "--output", required=True, help="Output Claude Shorts JSON path")
    args = p.parse_args()

    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"ERROR: input not found: {in_path}", file=sys.stderr)
        return 1

    data = json.loads(in_path.read_text(encoding="utf-8"))
    converted = convert(data)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(converted, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Converted {converted['word_count']} words across {len(converted['segments'])} segments -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
