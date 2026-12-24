#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Authorized Media Acquisition CLI (yt-dlp wrapper)

Supports:
  - metadata: extract clean JSON metadata without downloading media
  - video:    download authorized reference video (max 1080p MP4) into assets/reference-videos/
  - audio:    extract audio stem (WAV 48kHz stereo default) into assets/audio/

Only use on media you own, created, licensed, or are authorized to acquire.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def run_ytdlp(args: list[str], capture: bool = False) -> subprocess.CompletedProcess:
    cmd = ["yt-dlp", *args]
    return subprocess.run(cmd, capture_output=capture, text=True, check=True)


def cmd_metadata(args: argparse.Namespace) -> int:
    res = run_ytdlp(["--dump-json", "--no-download", "--no-playlist", args.url], capture=True)
    raw = json.loads(res.stdout)
    summary = {
        "id": raw.get("id"),
        "title": raw.get("title"),
        "uploader": raw.get("uploader"),
        "channel": raw.get("channel"),
        "duration": raw.get("duration"),
        "upload_date": raw.get("upload_date"),
        "webpage_url": raw.get("webpage_url"),
        "license": raw.get("license"),
        "ext": raw.get("ext"),
        "width": raw.get("width"),
        "height": raw.get("height"),
        "fps": raw.get("fps"),
        "view_count": raw.get("view_count"),
        "format_count": len(raw.get("formats") or []),
        "extractor": raw.get("extractor"),
    }
    if args.full:
        payload = raw
    else:
        payload = summary

    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = REPO_ROOT / out_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
        print(f"Metadata written to {out_path}")
    else:
        print(text, end="")
    return 0


def cmd_video(args: argparse.Namespace) -> int:
    dest = Path(args.dest)
    if not dest.is_absolute():
        dest = REPO_ROOT / dest
    dest.mkdir(parents=True, exist_ok=True)
    template = str(dest / "%(id)s_%(title).60s.%(ext)s")
    run_ytdlp(
        [
            "-f",
            f"bv*[height<={args.max_height}][vcodec^=avc1]+ba[acodec^=mp4a]/b[height<={args.max_height}]/b",
            "--merge-output-format",
            "mp4",
            "--write-info-json",
            "--no-playlist",
            "--restrict-filenames",
            "-o",
            template,
            args.url,
        ]
    )
    print(f"Downloaded authorized video into {dest}")
    return 0


def cmd_audio(args: argparse.Namespace) -> int:
    dest = Path(args.dest)
    if not dest.is_absolute():
        dest = REPO_ROOT / dest
    dest.mkdir(parents=True, exist_ok=True)
    template = str(dest / "%(id)s_%(title).60s.%(ext)s")
    ytdlp_args = [
        "-x",
        "--audio-format",
        args.format,
        "--no-playlist",
        "--restrict-filenames",
        "-o",
        template,
    ]
    if args.format == "wav":
        ytdlp_args.extend(["--postprocessor-args", "ffmpeg:-ar 48000 -ac 2"])
    ytdlp_args.append(args.url)
    run_ytdlp(ytdlp_args)
    print(f"Extracted audio ({args.format}) into {dest}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Authorized yt-dlp media acquisition helper")
    sub = p.add_subparsers(dest="command", required=True)

    pm = sub.add_parser("metadata", help="Extract metadata JSON without downloading media")
    pm.add_argument("url", help="Authorized media URL")
    pm.add_argument("--out", help="Optional output JSON path")
    pm.add_argument("--full", action="store_true", help="Write full raw yt-dlp info JSON")
    pm.set_defaults(func=cmd_metadata)

    pv = sub.add_parser("video", help="Download authorized reference video (MP4)")
    pv.add_argument("url", help="Authorized media URL")
    pv.add_argument("--dest", default="assets/reference-videos", help="Destination folder")
    pv.add_argument("--max-height", type=int, default=1080, help="Maximum video height")
    pv.set_defaults(func=cmd_video)

    pa = sub.add_parser("audio", help="Extract audio stem from authorized media")
    pa.add_argument("url", help="Authorized media URL")
    pa.add_argument("--dest", default="assets/audio", help="Destination folder")
    pa.add_argument("--format", default="wav", choices=["wav", "mp3", "m4a", "flac", "opus"])
    pa.set_defaults(func=cmd_audio)
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: yt-dlp exited with code {exc.returncode}", file=sys.stderr)
        if exc.stderr:
            print(exc.stderr.strip(), file=sys.stderr)
        return exc.returncode


if __name__ == "__main__":
    sys.exit(main())
