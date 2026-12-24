---
name: intelligent-video-director
description: Unified intelligent editing director for SAQIB AI VIDEO GENERATION 1.0. Routes editing, clipping, transcription, motion graphics, and delivery tasks to the single best tool across Ghost Editor, Claude Shorts, Whisper, FFmpeg, Remotion, and HyperFrames.
---

# Intelligent Video Director — Unified Editing Orchestrator

Selects the **right single workflow** across Phases 1–4 of **SAQIB AI VIDEO GENERATION 1.0** without activating unnecessary engines simultaneously.

## Decision Routing Matrix

| User Intent | Primary Skill / Engine | Supporting Tools (only if needed) |
| --- | --- | --- |
| Raw talking-head phone take → polished vertical Reel (best-take pick, pause cuts, jump cuts, SFX, style recipes) | [`ghost-intelligent-editor`](../ghost-intelligent-editor/SKILL.md) (`engines/ghost-editor/`) | `ffmpeg-skill` (QA/loudnorm), `multilingual-transcription` |
| Long-form video / podcast / tutorial → multiple viral vertical Shorts/Reels (transcript scoring, boundary snapping, Bold/Bounce/Clean captions) | [`intelligent-shorts-editor`](../intelligent-shorts-editor/SKILL.md) (`engines/claude-shorts/`) | `faster-whisper` (CPU INT8) or `whisper_to_shorts_json.py` |
| Speech-to-text, Hindi/English/Hinglish subtitles, SRT/VTT/JSON, word timestamps | [`multilingual-transcription`](../multilingual-transcription/SKILL.md) (`scripts/transcribe_audio.py`) | `faster-whisper` INT8 for fast English/multilingual CPU runs |
| Authorized URL metadata / reference download / audio pull | [`media-acquisition`](../media-acquisition/SKILL.md) (`scripts/acquire_media.py` / `yt-dlp`) | `ffmpeg-skill` (`probe.py`) |
| Direct FFmpeg edit: cut, trim, join, silence removal, LUT color grade, loudness `-14 LUFS`, reframe, platform check | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) (42 tools) | `ffmpeg-usage` (quick CLI recipes) |
| Programmatic React/TypeScript templates, parameterized Reels, data visuals, `@remotion/captions` | [`remotion-video-engine`](../remotion-video-engine/SKILL.md) (`engines/remotion/`) | `remotion-best-practices`, `remotion-captions` |
| HTML/CSS/SVG/Canvas web-native animations, UI mockups, slideshows | [`hyperframes-video-engine`](../hyperframes-video-engine/SKILL.md) (`engines/hyperframes/`) | `hyperframes`, `hyperframes-cli` |
| Rendering engine choice only (FFmpeg vs Remotion vs HyperFrames) | [`video-rendering-router`](../video-rendering-router/SKILL.md) | — |

## Hardware & Cost Discipline

- **Compute reality:** CPU-only (`4 vCPUs`, `15 GiB RAM`, no CUDA/NVENC). Always prefer `libx264`, `faster-whisper` `compute_type="int8"`, `openai-whisper` `device="cpu" fp16=False`, Remotion `--gl=swangle --concurrency=2`, and HyperFrames `--no-browser-gpu --workers 2`.
- **Zero paid APIs:** Keep Ghost Editor's optional `GEMINI_API_KEY`, `ELEVENLABS_API_KEY`, and Zernio publishing integrations **disabled** unless the user explicitly approves.
- **Verification contract:** Never claim a render or edit succeeded without `ffprobe` output, exit code `0`, and visual frame inspection.
- **Single-engine discipline:** Do not invoke Ghost Editor AND Claude Shorts AND HyperFrames AND Remotion all on one job unless explicitly justified.
