---
name: media-acquisition
description: Authorized reference video acquisition, metadata extraction, audio extraction, and asset organization using yt-dlp. Use whenever the user asks to inspect media metadata, download an authorized reference video, or extract audio stems into assets/. Respect platform restrictions and copyright permissions.
---

# Media Acquisition (`yt-dlp`)

Local, zero-cost media metadata inspection and authorized reference video acquisition powered by [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) (`The Unlicense`, pinned `2026.12.12`).

## Compliance Rules

- Only acquire videos, audio, or metadata the user owns, created, licensed, or is explicitly authorized to use (including Creative Commons or public-domain references).
- Never bypass paywalls, DRM, authentication barriers, CAPTCHAs, or platform terms of service.
- Do not commit large downloaded third-party videos or copyrighted media into Git.
- Always store outputs in the designated SAQIB asset folders:
  - Reference videos: `assets/reference-videos/`
  - Raw footage: `assets/raw-footage/`
  - Extracted audio: `assets/audio/`
  - Music tracks (authorized/royalty-free only): `assets/music/`

## Reusable CLI Helper

Run [`scripts/acquire_media.py`](../../scripts/acquire_media.py) (from the repo root):

```bash
# Check yt-dlp version and capabilities
yt-dlp --version

# Inspect metadata as clean JSON without downloading
python3 scripts/acquire_media.py metadata "<AUTHORIZED_URL>" --out reports/media_meta.json

# Download authorized reference video (1080p max MP4)
python3 scripts/acquire_media.py video "<AUTHORIZED_URL>" --dest assets/reference-videos

# Extract audio only (WAV 48kHz stereo for editing / transcription)
python3 scripts/acquire_media.py audio "<AUTHORIZED_URL>" --dest assets/audio --format wav
```

## Direct `yt-dlp` Recipes

```bash
# Metadata only (no download)
yt-dlp --dump-json --no-download --no-playlist "<URL>"

# List available formats
yt-dlp --list-formats --no-playlist "<URL>"

# Download best H.264/AAC MP4 up to 1080p into assets/reference-videos/
yt-dlp -f "bv*[height<=1080][vcodec^=avc1]+ba[acodec^=mp4a]/b[height<=1080]" \
  --merge-output-format mp4 \
  --write-info-json \
  --no-playlist \
  -o "assets/reference-videos/%(id)s_%(title).60s.%(ext)s" "<URL>"

# Extract 48kHz stereo WAV for Whisper or editing
yt-dlp -x --audio-format wav --postprocessor-args "ffmpeg:-ar 48000 -ac 2" \
  --no-playlist \
  -o "assets/audio/%(id)s.%(ext)s" "<URL>"
```

## Handoff

- After acquiring reference media or audio, verify streams using `python3 .agents/skills/ffmpeg-skill/scripts/probe.py <file> --json`.
- For speech transcription, hand off audio to the `multilingual-transcription` skill.
- For editing, reframing, cutting, or captioning, hand off to `ffmpeg-skill` via `core-video-editor`.
