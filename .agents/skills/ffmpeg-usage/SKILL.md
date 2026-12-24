---
name: ffmpeg-usage
description: Complementary FFmpeg command recipes, format decision guides, and social-media encoding best practices adapted from ychoi-kr/claude-ffmpeg-skill. Use alongside the primary executable ffmpeg-skill when you need quick one-liner recipes, GIF conversion, concat method selection, or raw FFmpeg flag guidance.
---

# ffmpeg-usage (Complementary Reference Skill)

Adapted for **Google Antigravity** from [`ychoi-kr/claude-ffmpeg-skill`](https://github.com/ychoi-kr/claude-ffmpeg-skill) (`MIT License`, tag `v0.2`, commit `b88cb5ce08337ab55c66c67674100b8de29cf232`).

> **Role Split (No Duplication / No Conflict):**
> - **Primary executable engine:** [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) (`kajisho5/ffmpeg-skill`) — always prefer its verified Python tools (`probe.py`, `cut.py`, `join.py`, `silence.py`, `caption.py`, `color.py`, `loudness.py`, `fit.py`, `export.py`, `look.py`, `check.py`, `verify.py`) for structured edits, JSON probes, and automated verification.
> - **This skill (`ffmpeg-usage`):** Quick-reference FFmpeg CLI recipes, concat strategy selection, format conversions, GIF creation, and raw filter patterns when writing custom pipelines or debugging FFmpeg commands.

## Format Conversion & Compression Recipes

```bash
# MP4 to WebM (VP9 + Opus)
ffmpeg -i input.mp4 -c:v libvpx-vp9 -crf 30 -b:v 0 -c:a libopus output.webm

# Web-optimized H.264 MP4 (progressive start)
ffmpeg -i input.mp4 -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k output.mp4

# High-quality palette GIF from time range (e.g., 5s starting at 10s)
ffmpeg -ss 00:00:10 -t 5 -i input.mp4 \
  -vf "fps=10,scale=480:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" output.gif
```

## Audio Quick Recipes

```bash
# Extract 48kHz stereo WAV for Whisper / editing
ffmpeg -i input.mp4 -vn -acodec pcm_s16le -ar 48000 -ac 2 output.wav

# Convert WAV to AAC M4A
ffmpeg -i input.wav -c:a aac -b:a 192k output.m4a

# Mix background music beneath video dialogue
ffmpeg -i video.mp4 -i music.mp3 -filter_complex "[0:a][1:a]amix=inputs=2:duration=first" -c:v copy -c:a aac -b:a 192k output.mp4
```

## Concatenation Strategy Guide

- **Method 1 — Concat Protocol** (`.ts`, `.mpg`, `.mp3`, `.aac` only; NOT MP4/MOV/MKV):
  `ffmpeg -i "concat:a.ts|b.ts" -c copy out.ts`
- **Method 2 — Concat Demuxer** (same codec/resolution MP4/MOV/MKV, lossless):
  `ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4`
- **Method 3 — Concat Filter** (mixed codecs/resolutions, re-encodes):
  `ffmpeg -i v1.mp4 -i v2.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" out.mp4`

## Platform Export Quick Presets

```bash
# YouTube 16:9 / high quality
ffmpeg -i input.mp4 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k -ar 48000 youtube.mp4

# Instagram Reels / YouTube Shorts / TikTok (9:16 vertical, SAQIB standard)
ffmpeg -i input.mp4 \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black" \
  -r 30 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart \
  -c:a aac -b:a 192k -ar 48000 -ac 2 vertical_1080x1920.mp4
```

## Subtitle & Thumbnail Quick Recipes

```bash
# Burn SRT subtitles (use force_style for custom font/margin)
ffmpeg -i input.mp4 -vf "subtitles=captions.srt:force_style='FontName=Inter,FontSize=20,Alignment=2,MarginV=90'" output.mp4

# Soft subtitle mux (lossless)
ffmpeg -i input.mp4 -i captions.srt -c copy -c:s mov_text output.mp4

# Single thumbnail frame
ffmpeg -i input.mp4 -ss 00:00:05 -frames:v 1 thumbnail.jpg
```

## Antigravity Verification Checklist

1. Probe inputs first with `ffprobe` or `.agents/skills/ffmpeg-skill/scripts/probe.py`.
2. Prefer `-c copy` for lossless trims/remuxes when exact frame accuracy is not required.
3. Always confirm `-pix_fmt yuv420p` and `-movflags +faststart` for MP4 delivery.
4. **Never** create static-image-only videos as substitutes for motion deliverables (permanent SAQIB rule).
5. Verify every exported file with `ffprobe` and inspect rendered contact frames before reporting completion.

## Attribution & Examples

- Upstream MIT license preserved in [`LICENSE`](LICENSE).
- Original README preserved in [`UPSTREAM_README.md`](UPSTREAM_README.md).
- Upstream examples preserved in [`examples/`](examples/).
