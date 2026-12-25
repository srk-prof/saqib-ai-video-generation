# MASTER SYSTEM — SAQIB AI VIDEO GENERATION 1.0

Standalone, local-first, CPU-compatible AI video creation, spatial talking-head editing, motion graphics, and 3D rendering system.

## Architecture Layers

1. **Master Orchestration:** [`saqib-master-video-director`](.agents/skills/saqib-master-video-director/SKILL.md) · [`scripts/master_director.py`](scripts/master_director.py) · [`workflows/production_modes.json`](workflows/production_modes.json)
2. **Project Schema & Checkpoints:** [`templates/project-schema.json`](templates/project-schema.json) · [`templates/project.template.json`](templates/project.template.json)
3. **Acquisition & Transcription (Phase 2):** `yt-dlp 2026.12.12`, `openai-whisper 20250625`, `faster-whisper 1.2.1` (CPU INT8), `scripts/acquire_media.py`, `scripts/transcribe_audio.py`, `scripts/whisper_to_shorts_json.py`
4. **Core Video/Audio DSP (Phase 2):** `ffmpeg 6.1.1-3ubuntu5`, `kajisho5/ffmpeg-skill` (42 tools), `ychoi-kr/claude-ffmpeg-skill` (reference recipes)
5. **Programmatic Rendering (Phase 3):** Remotion `4.0.551` (`engines/remotion/`) · HyperFrames `0.10.69` (`engines/hyperframes/`)
6. **Intelligent Editing (Phase 4):** Ghost Editor `0.5.0` (`engines/ghost-editor/`) · Claude Shorts `1.0.0` (`engines/claude-shorts/`)
7. **Motion Graphics & SFX (Phase 5):** `iart-ai/motion-skills`, `Barty-Bart/motion-graphics` (MIT + 109 CC0 SFX), `remotion-dev/skills`, `gsap 3.15.1`, `lottie-web 5.13.0`, `engines/remotion/src/components/spatial/`
8. **3D Graphics Engine (Phase 6):** Three.js `0.188.0`, `@react-three/fiber 9.8.2`, `@react-three/drei 10.7.9`, `@remotion/three 4.0.551` (WebGL2 ANGLE/SwiftShader `--gl=swangle --concurrency=1`)
9. **AI Motion Prep & Discovery Catalog (Phase 7):** Isolated GPU-blocked `LPengYang/MotionClone` spec (`engines/motionclone/`) · 746-repo CC0 catalog (`engines/video-skills-catalog.json`, `scripts/discover_video_skills.py`)
10. **Spatial Talking Head Engine (Phase 8):** `engines/spatial_talking_head/` (`mediapipe 1.5.0`, `opencv-python-headless 5.1.0.95`, `rembg[cpu] 2.0.98`, `onnxruntime 1.32.0`) + `Phase8SpatialTalkingHead.tsx`
11. **Final QC (Phase 9):** [`scripts/final_qc.py`](scripts/final_qc.py)

## Hardware & Cost Policy

- **Default VM profile:** Ubuntu 24.04 x86_64, 4 vCPUs, 15 GiB RAM, ~78 GiB free disk, **CPU-only (no NVIDIA GPU / CUDA)**.
- **Zero paid APIs:** All default workflows run locally at zero API cost.
- **CPU safety:** Use `540×960` preview renders before final `1080×1920`, `--gl=swangle --concurrency=1` for WebGL2, and scene checkpoints so only edited scenes re-render.
