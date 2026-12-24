---
name: core-video-editor
description: Unified orchestrator skill for SAQIB AI VIDEO GENERATION core video editing workflows. Automatically routes tasks across media-acquisition (yt-dlp), multilingual-transcription (Whisper), primary executable engine (ffmpeg-skill), and complementary recipes (ffmpeg-usage).
---

# Core Video Editor — Unified Orchestration Skill

Routes every editing, acquisition, transcription, grading, audio mastering, and export task to the right verified tool in **SAQIB AI VIDEO GENERATION 1.0**.

## Tool Routing Matrix

| Task Type | Primary Skill / Tool | Notes |
| --- | --- | --- |
| Authorized URL metadata / reference download / audio pull | [`media-acquisition`](../media-acquisition/SKILL.md) (`scripts/acquire_media.py` / `yt-dlp`) | Respect permissions & copyright |
| Hindi / English / Hinglish speech-to-text, SRT/VTT/JSON, word timing | [`multilingual-transcription`](../multilingual-transcription/SKILL.md) (`scripts/transcribe_audio.py` / Whisper) | CPU-only PyTorch, zero paid APIs |
| Probe media streams & specs | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) (`scripts/probe.py`) | Always probe before planning |
| Precision cut, trim, jump cut | `ffmpeg-skill` (`scripts/cut.py`) | Prefers lossless when aligned |
| Concatenate / join clips | `ffmpeg-skill` (`scripts/join.py`) | Use `xfade` for transitions |
| Silence removal / dead air cleanup | `ffmpeg-skill` (`scripts/silence.py`) | Ideal for talking-head Reels/Shorts |
| Vertical 9:16 reframing / crop / pad | `ffmpeg-skill` (`scripts/fit.py`, `scripts/crop.py`, `scripts/pad.py`) | Targets `1080×1920` |
| Burn-in subtitles / captions / karaoke | `ffmpeg-skill` (`scripts/caption.py`) | Pair with Whisper `.srt`/`.json` |
| Text / logo / graphic overlays | `ffmpeg-skill` (`scripts/overlay.py`, `scripts/graphics.py`) | Brand safe margins |
| Audio cleanup, denoise, EQ, mixing | `ffmpeg-skill` (`scripts/denoise.py`, `scripts/audio.py`) | Preserve dialogue clarity |
| EBU R128 loudness normalization | `ffmpeg-skill` (`scripts/loudness.py`) | Target `-14 LUFS`, `-1.0 dBTP` for Reels/Shorts |
| Color correction & `.cube` LUT grading | `ffmpeg-skill` (`scripts/color.py`) | Dark cinematic aesthetic |
| Speed adjustments & ramps | `ffmpeg-skill` (`scripts/speedramp.py`) | Smooth audio pitch handling |
| Platform exports & delivery checks | `ffmpeg-skill` (`scripts/export.py`, `scripts/check.py`) | Instagram Reels, YouTube Shorts |
| Visual frame-sheet verification | `ffmpeg-skill` (`scripts/look.py`, `scripts/verify.py`) | Inspect PNG contact sheet |
| Quick custom CLI one-liners, GIFs, raw filter patterns | [`ffmpeg-usage`](../ffmpeg-usage/SKILL.md) | Complementary reference only |
| Environment diagnostics (on error) | `python3 .agents/skills/ffmpeg-skill/scripts/_contract.py doctor` | Lists 94+ FFmpeg capabilities |

## Standard End-to-End Production Chain

1. **Acquire (if needed):** `media-acquisition` → save into `assets/reference-videos/` or `assets/audio/`.
2. **Probe:** `python3 .agents/skills/ffmpeg-skill/scripts/probe.py <input> --json`.
3. **Transcribe (if spoken audio):** `multilingual-transcription` → `.srt` + `.vtt` + `.json`.
4. **Edit in order:** color/LUT → cut → join/transitions → silence removal → vertical fit (`1080×1920`) → captions/overlays → audio cleanup/mix → loudness (`-14 LUFS`) → export (`libx264`, `yuv420p`, `30 fps`, `AAC 48 kHz stereo`, `+faststart`).
5. **Verify:** Run `ffprobe` (or `probe.py`), `check.py --platform`, AND visually inspect extracted frames with `look.py` or `ffmpeg` snapshots.

## Non-Negotiable Rules

- Never substitute still images for motion video deliverables.
- Never overwrite original source assets in `assets/raw-footage/`.
- Never use paid APIs without explicit user approval.
- Never report completion without real `ffprobe`, exit code, and visual verification evidence.
