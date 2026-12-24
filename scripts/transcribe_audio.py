#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Local Multilingual Transcription CLI (OpenAI Whisper)

Supports:
  - Hindi (hi), English (en), Hinglish/mixed-language, and auto-detect
  - CPU-compatible inference (fp16=False on CPU, automatic device selection)
  - SRT, VTT, and structured JSON output with segment-level & word-level timing
  - Zero paid APIs; model weights cached outside Git in ~/.cache/whisper/
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch
import whisper


def fmt_srt_time(seconds: float) -> str:
    ms = max(0, int(round(seconds * 1000.0)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


def fmt_vtt_time(seconds: float) -> str:
    return fmt_srt_time(seconds).replace(",", ".")


def write_srt(segments: list[dict], path: Path) -> None:
    lines: list[str] = []
    for idx, seg in enumerate(segments, start=1):
        start = fmt_srt_time(float(seg["start"]))
        end = fmt_srt_time(float(seg["end"]))
        text = seg["text"].strip()
        lines.append(f"{idx}\n{start} --> {end}\n{text}\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_vtt(segments: list[dict], path: Path) -> None:
    lines: list[str] = ["WEBVTT\n"]
    for seg in segments:
        start = fmt_vtt_time(float(seg["start"]))
        end = fmt_vtt_time(float(seg["end"]))
        text = seg["text"].strip()
        lines.append(f"{start} --> {end}\n{text}\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Local multilingual Whisper transcription")
    parser.add_argument("input", help="Input audio or video file path")
    parser.add_argument("--model", default="base", choices=["tiny", "base", "small", "medium", "large", "large-v3-turbo"],
                        help="Whisper model size (default: base for fast CPU execution)")
    parser.add_argument("--language", default=None, help="ISO language code (e.g. en, hi); omit for auto-detect")
    parser.add_argument("--task", default="transcribe", choices=["transcribe", "translate"])
    parser.add_argument("--initial-prompt", default=None, help="Optional prompt bias (useful for Hinglish/terms)")
    parser.add_argument("--word-timestamps", action="store_true", help="Include word-level timing in JSON")
    parser.add_argument("--out-dir", default="reports/transcripts", help="Directory for SRT/VTT/JSON outputs")
    args = parser.parse_args()

    in_path = Path(args.input).resolve()
    if not in_path.is_file():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = Path(__file__).resolve().parent.parent / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    use_fp16 = device == "cuda"

    print(f"Loading Whisper model='{args.model}' on device='{device}' (fp16={use_fp16})...")
    model = whisper.load_model(args.model, device=device)

    transcribe_kwargs = {
        "task": args.task,
        "fp16": use_fp16,
        "word_timestamps": args.word_timestamps,
        "verbose": False,
    }
    if args.language:
        transcribe_kwargs["language"] = args.language
    if args.initial_prompt:
        transcribe_kwargs["initial_prompt"] = args.initial_prompt

    print(f"Transcribing: {in_path}")
    result = model.transcribe(str(in_path), **transcribe_kwargs)

    segments = result.get("segments") or []
    stem = in_path.stem
    srt_path = out_dir / f"{stem}.srt"
    vtt_path = out_dir / f"{stem}.vtt"
    json_path = out_dir / f"{stem}.json"

    write_srt(segments, srt_path)
    write_vtt(segments, vtt_path)

    payload = {
        "source": str(in_path),
        "model": args.model,
        "device": device,
        "whisper_version": whisper.__version__,
        "language": result.get("language"),
        "task": args.task,
        "word_timestamps": args.word_timestamps,
        "text": (result.get("text") or "").strip(),
        "segment_count": len(segments),
        "segments": [
            {
                "id": seg.get("id"),
                "start": round(float(seg.get("start", 0.0)), 3),
                "end": round(float(seg.get("end", 0.0)), 3),
                "text": (seg.get("text") or "").strip(),
                "words": [
                    {
                        "word": w.get("word", "").strip(),
                        "start": round(float(w.get("start", 0.0)), 3),
                        "end": round(float(w.get("end", 0.0)), 3),
                        "probability": round(float(w.get("probability", 0.0)), 4),
                    }
                    for w in (seg.get("words") or [])
                ]
                if args.word_timestamps
                else [],
            }
            for seg in segments
        ],
    }
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Language detected/used: {payload['language']}")
    print(f"Segments: {len(segments)}")
    print(f"Text: {payload['text']}")
    print(f"Wrote:\n  SRT:  {srt_path}\n  VTT:  {vtt_path}\n  JSON: {json_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
