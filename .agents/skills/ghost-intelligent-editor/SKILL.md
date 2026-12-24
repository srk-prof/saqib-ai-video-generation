---
name: ghost-intelligent-editor
description: Antigravity-adapted Ghost Editor (kurbaitaev/ghost-editor v0.5.0, commit daff16f6) in engines/ghost-editor/. Handles talking-head reel editing, best-take selection, silence/pause removal, word-level captions, intelligent jump cuts, B-roll/motion graphics, kinetic typography, SFX, 20 named style recipes, 7 presets, and QA checks using local FFmpeg, Whisper, and HyperFrames. External paid APIs disabled by default.
---

# Ghost Intelligent Editor (`kurbaitaev/ghost-editor`)

Adapted for **Google Antigravity** from [`kurbaitaev/ghost-editor`](https://github.com/kurbaitaev/ghost-editor) (`MIT License`, tag `v0.5.0`, pinned commit `daff16f62155f4d21877700dcc69c5b0bfb5a48f`).

Engine root (`$S`): [`engines/ghost-editor/`](../../../engines/ghost-editor/)

## Preserved Assets & Capabilities (Local / CPU-Compatible)

- **20 Style Recipes** (`engines/ghost-editor/recipes/`): `caption-news`, `clean-os`, `data-story`, `explainer-vector`, `halftone-dossier`, `hologram-hud`, `kinetic-doc`, `news-package`, `paper-collage`, `pov-montage`, `product-page`, `result-podcast`, `seoul-list`, `solomon`, `stan-style`, `step-deck`, `swiss-grid`, `tactile-paper`, `telestrator`, `whiteboard`
- **7 Editing Style Presets** (`engines/ghost-editor/styles/`): `cinematic`, `clean`, `editorial`, `kinetic`, `launch`, `meme`, `pop`
- **Media Library** (`engines/ghost-editor/library/`): bundled `sfx/` (7.3 MB), `luts/`, `models/` (3.7 MB), `emoji/`, `memes/`, `music/`
- **Core Local Scripts** (`engines/ghost-editor/scripts/`):
  - Best-take & pause editing: `takes.py`, `vad_pauses.py`, `autocut.py`, `plan_cut.py`, `open_pause.py`, `voice_smooth.py`, `voice_enhance.py`
  - Transcription & captions: `transcribe.py`, `islands_tx.py`, `subcheck.py`, `font_metrics.py` (prefer reusing verified Phase 2 `scripts/transcribe_audio.py` or `faster-whisper` INT8 on CPU)
  - Framing, face tracking & look: `facescan.py`, `face_track.py`, `headpose.py`, `headangle.py`, `headmotion.py`, `house_look.py`, `film_look.py`, `gen_luts.py`, `grade_lib.py`
  - Motion scenes & build: `build.mjs`, `components.py`, `cutout_fx.py`, `transitions.py`, `cover_windows.py`
  - Visual & cut QA: `allframes_qa.py`, `framecheck.py`, `eyestrip.py`, `qa.py`, `qa_cut.py`, `approval_sheet.py`, `audition.py`, `render_report.py`
- **Reference Docs** (`engines/ghost-editor/references/`): `broll.md`, `cutout-fx.md`, `reel-json.md`, `sound-and-memes.md`, `styles.md`, `take-selection.md`

## Antigravity Adaptation Notes

- Replace upstream `~/.claude/skills/ghost-editor` with `engines/ghost-editor` relative to the repo root.
- **Skip** upstream `update_check.sh` / `update.sh` (repository versions are pinned in `engines/registry.json`).
- **Reuse Phase 2/3 engines:** FFmpeg `6.1.1` (system), Whisper (`scripts/transcribe_audio.py` / `faster-whisper` CPU INT8), and HyperFrames **`0.10.69`** (`engines/hyperframes/` — upstream `HF_VERSION` notes `0.8.159`; do **not** downgrade Phase 3).
- **No external uploads or publishing:** upstream `skills/zernio` social-posting skill is intentionally excluded.

## Disabled Optional External API Dependencies

These upstream scripts require external API keys and are **disabled unless explicitly approved by the user**:

- `GEMINI_API_KEY`: `broll_vision.py`, `broll_qa.py`, `reference_study.py`, `gem_audit.py`, `own_footage.py --describe`, `image_pick.py`
- `ELEVENLABS_API_KEY`: `tts_elevenlabs.py`
- **Zernio publishing API**: excluded (`skills/zernio` not installed)

## Rules

- Always inspect upstream script requirements before execution.
- Use CPU-compatible defaults (`libx264`, `faster-whisper` INT8 or `openai-whisper` CPU).
- Always verify rendered MP4 outputs with `ffprobe` and visual frame inspection.
- Never substitute still images for motion video deliverables.
