---
name: intelligent-shorts-editor
description: Antigravity-adapted Claude Shorts (AgriciDaniel/claude-shorts v1.0.0, commit a369fad9) in engines/claude-shorts/. Handles long-form to vertical 9:16 short-form conversion, transcript-based clip scoring, audio-aware boundary snapping, smart reframing, Remotion animated captions (Bold/Bounce/Clean), hook overlays, progress bars, and platform exports. CPU INT8 faster-whisper + Phase 2 Whisper adapter.
---

# Intelligent Shorts Editor (`AgriciDaniel/claude-shorts`)

Adapted for **Google Antigravity** from [`AgriciDaniel/claude-shorts`](https://github.com/AgriciDaniel/claude-shorts) (`MIT License`, tag `v1.0.0`, pinned commit `a369fad9d84287edbb8fa3ab515f268e770f683b`).

Engine root: [`engines/claude-shorts/`](../../../engines/claude-shorts/)

## Zero Paid APIs — 100% Local Workflow

Upstream `claude-shorts` uses **no external API keys**. All transcription, scoring (performed by Antigravity using `references/scoring-rubric.md`), boundary snapping, reframing, Remotion rendering, and FFmpeg exports run locally.

## Preserved Scripts & Templates

- **Executable Scripts** (`engines/claude-shorts/scripts/`):
  - `preflight.sh` — validates input video, disk space, and system tools
  - `detect_gpu.sh` — JSON hardware/NVENC probe (honestly reports CPU-only when no GPU is present)
  - `transcribe.py` — dual-format `{segments[], captions[]}` word-timestamp JSON using `faster-whisper` (CPU `int8`)
  - `detect_content.py` — classifies talking-head, screen recording, or podcast
  - `snap_boundaries.py` — snaps cut points to word boundaries, sentence endings, and audio silences
  - `compute_reframe.py` — computes smooth 9:16 vertical crop coordinates (with cursor tracking for screen recordings)
  - `export.sh` — platform-optimized export encoding (YouTube Shorts, Instagram Reels, TikTok)
  - `validate.sh` — output validation checks
- **Remotion Shorts Templates** (`engines/claude-shorts/remotion/src/`):
  - Caption styles: `BoldCaptions.tsx` (ALL CAPS, highlight), `BounceCaptions.tsx` (spring pop, rotating colors), `CleanCaptions.tsx` (minimal fade)
  - Overlays & layout: `HookOverlay.tsx`, `ProgressBar.tsx`, `VideoFrame.tsx`, `ShortVideo.tsx`, `useCaptionPages.ts`
- **Reference Guides** (`engines/claude-shorts/references/`): `scoring-rubric.md`, `caption-styles.md`, `platform-specs.md`, `remotion-patterns.md`

## CPU-Only Transcription & Adapter

Because this environment has **no CUDA GPU**:

1. **Primary (`faster-whisper` CPU INT8):**
   ```bash
   python3 engines/claude-shorts/scripts/transcribe.py input.mp4 \
     --output transcript.json --model base --device cpu --compute-type int8
   ```
2. **Phase 2 Whisper Fallback Adapter (`openai-whisper` → Claude Shorts JSON):**
   ```bash
   python3 scripts/transcribe_audio.py input.wav --model base --word-timestamps --out-dir reports/transcripts
   python3 scripts/whisper_to_shorts_json.py reports/transcripts/input.json --output reports/transcripts/input_shorts.json
   ```

## Antigravity 10-Step Workflow (Replacing Claude-Specific Prompts)

1. `bash engines/claude-shorts/scripts/preflight.sh <video>`
2. `bash engines/claude-shorts/scripts/detect_gpu.sh` (select CPU `libx264` when `gpu_detected: false`)
3. Transcribe with `faster-whisper` CPU `int8` **or** `scripts/whisper_to_shorts_json.py`
4. Detect content type (`detect_content.py`)
5. Score 8–12 candidate segments using `engines/claude-shorts/references/scoring-rubric.md` (5-dimension rubric: hook strength, coherence, emotion, value density, payoff)
6. Present candidates cleanly to the user for approval (or execute user-specified segment)
7. Snap boundaries (`snap_boundaries.py`) to avoid mid-word or mid-sentence cuts
8. Compute 9:16 vertical crop (`compute_reframe.py`) and extract clip with FFmpeg / `ffmpeg-skill` `cut.py`
9. Render animated captions (`Bold` / `Bounce` / `Clean`), hook overlay, and progress bar via Remotion (`engines/claude-shorts/remotion/`)
10. Export (`export.sh` / `ffmpeg-skill` `check.py --platform shorts|reels`) and verify with `ffprobe` + visual frame inspection

## Rules

- Never claim GPU/NVENC or CUDA acceleration when `detect_gpu.sh` reports `gpu_detected: false`.
- Always pass `--gl=swangle --concurrency=2` when rendering Remotion compositions on CPU-only hosts.
- Never substitute FFmpeg-only output for a failed Remotion Shorts render.
