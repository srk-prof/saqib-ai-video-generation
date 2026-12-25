# SAQIB AI VIDEO GENERATION — Permanent Project Instructions (`AGENTS.md`)

## Identity & Purpose

**SAQIB AI VIDEO GENERATION (v1.0)** is a completely independent, standalone AI video creation and editing system built exclusively for:

- Personal brand content
- AI educational videos
- Instagram Reels & YouTube Shorts (9:16 vertical, 1080×1920)
- Motion graphics & kinetic typography
- 3D animation pipelines
- Professional automated video editing & audio mastering

This repository is strictly standalone. Do **not** connect, import, or copy code, assets, or configs from any previous project.

---

## Permanent Rules (Non-Negotiable)

1. **Never substitute still images for videos.** Every video deliverable must contain genuine frame-by-frame motion, animated elements, transitions, and audio where specified.
2. **Never claim successful execution without evidence.** Always verify builds, renders, exports, and codecs using real tool output (`ffprobe`, frame inspection, test exit codes, git status).
3. **Never use paid APIs without explicit user approval.** Default strictly to local, open-source, self-hosted, or zero-cost workflows.
4. **Preserve all verified configurations in GitHub.** Commit reproducible configs (`.agents/environment.json`, `scripts/setup.sh`, `requirements.txt`, `AGENTS.md`, verification scripts, tests, and reports). Never commit secrets, API keys, tokens, or `.env` files.
5. **External repository discipline.** This foundation phase prepares the architecture for integrating **15 external GitHub repositories** in subsequent phases. Do **not** clone, vendor, or install those external repositories until explicitly instructed in their dedicated integration phase.
6. **Hardware honesty.** Always account for actual compute constraints (verify CPU/RAM/disk/GPU before selecting models or codecs). In CPU-only cloud environments, prefer `libx264` software encoding and lightweight rendering pipelines over CUDA-only workflows.

---

## Architecture & Directory Structure

| Path | Responsibility |
| --- | --- |
| `.agents/environment.json` | Reproducible cloud VM environment configuration (`install` hook) |
| `.agents/skills/` | Reusable repo-scoped agent skills added across phases |
| `assets/raw-footage/` | Source camera clips and screen recordings |
| `assets/reference-videos/` | Style, pacing, and editing reference videos |
| `assets/images/` | Brand visuals, thumbnails, and graphic overlays |
| `assets/audio/` | Voiceovers, narration stems, and processed dialogue |
| `assets/music/` | Royalty-free and synthesized background music tracks |
| `assets/fonts/` | Licensed custom typefaces for consistent typography |
| `assets/sound-effects/` | Transition whooshes, hits, risers, and UI SFX |
| `engines/` | Pluggable video/motion/3D/audio engine adapters (`registry.json` tracks future 15 external repos) |
| `workflows/` | Repeatable end-to-end production pipelines (Reels, Shorts, educational explainers) |
| `templates/` | Reusable scene layouts, color palettes, caption styles, and transitions |
| `scripts/` | Setup, rendering, audio synthesis, and verification CLI scripts |
| `projects/` | Per-video project workspaces (scripts, timelines, manifests) |
| `exports/` | Rendered deliverable MP4 outputs |
| `tests/` | Automated verification suites (FFprobe spec checks, motion/frame delta checks) |
| `reports/` | Evidence logs, FFprobe JSON dumps, and phase completion reports |

---

## Default Vertical Video Export Standard (Reels / Shorts)

- **Resolution:** `1080×1920` (9:16 portrait)
- **Frame Rate:** `30 fps` (constant frame rate, `r_frame_rate=30/1`)
- **Video Codec:** `H.264` (`libx264`), pixel format `yuv420p`, `movflags +faststart`
- **Audio Codec:** `AAC` (`48000 Hz`, stereo, `>=192 kbps`)
- **Quality Target:** CRF `18–20`, preset `medium` (or faster when iterating in tests)
- **Theme Default:** Dark premium aesthetic (deep obsidian/midnight slate `#07090F`, luminous cyan `#38BDF8`, electric indigo `#6366F1`, crisp white `#F8FAFC`)

---

## Reproducible Setup & Verification Commands

```bash
# Install / verify environment (idempotent)
bash scripts/setup.sh

# Generate Phase 1 10-second verification video
python3 scripts/render_phase1_test.py

# Verify exported MP4 against spec (FFprobe + motion delta + audio energy)
python3 tests/verify_phase1_video.py
```

---

## Future Integration Contract (`engines/registry.json`)

Each of the 15 planned external GitHub repositories will be integrated into `engines/<engine-id>/` (or via a dedicated adapter script) with:

- Explicit license & cost audit (no paid APIs without approval)
- Pinning to a specific commit/tag or version
- Compute requirement tag (`cpu-ok`, `gpu-recommended`, `gpu-required`)
- Smoke test in `tests/` proving real execution
- Registration entry in `engines/registry.json`

Do not modify this contract without documenting the decision in `reports/`.

---

## Active Skill & License Governance (Updated Phase 9 — Final Master Integration)

- **Master Orchestrator (Phase 9):** [`saqib-master-video-director`](.agents/skills/saqib-master-video-director/SKILL.md) + [`scripts/master_director.py`](scripts/master_director.py) + [`scripts/final_qc.py`](scripts/final_qc.py) + [`workflows/production_modes.json`](workflows/production_modes.json) + [`templates/project-schema.json`](templates/project-schema.json). Natural-language workflows (English / Hindi / Hinglish) are documented in [`USER_GUIDE.md`](USER_GUIDE.md); status matrix in [`CAPABILITIES.md`](CAPABILITIES.md).
- **Skill Registry:** [`engines/skills-registry.json`](engines/skills-registry.json) tracks all **96** validated `.agents/skills/` entries (zero duplicates, zero missing files).
- **Spatial Talking Head Engine (Phase 8):** Executable local CPU pipeline in `engines/spatial_talking_head/` (`segmenter.py`, `temporal_stabilizer.py`, `tracker.py`, `speech_to_graphics.py`, `compositor.py`, `sound_design.py`, `qc_validator.py`, `download_models.py`, `model_manifest.json`) powered by `mediapipe==1.5.0` (installed `--no-deps` to avoid conflicting `opencv-contrib-python`), `opencv-python-headless==5.1.0.95`, `rembg[cpu]==2.0.98`, and `onnxruntime==1.32.0` (`CPUExecutionProvider`). Model weights (`*.tflite`, `*.task`, `*.onnx`) are gitignored and downloaded with SHA-256 verification.
- **Video Skills Discovery Catalog:** [`engines/video-skills-catalog.json`](engines/video-skills-catalog.json) indexes **746** repositories from `zhuyansen/awesome-claude-video-skills` (`fb9d085d`, CC0 1.0 list/text) across 17 categories via [`scripts/discover_video_skills.py`](scripts/discover_video_skills.py). Upstream `security_grade` metadata is **unverified** — always inspect source code and `LICENSE` independently before installing any repo.
- **MotionClone GPU Isolation:** `LPengYang/MotionClone` (`8b3d937f`) has no `LICENSE` file and requires CUDA/Python `3.11.3`/PyTorch `2.0.1+cu118`. Prepared specs live in `engines/motionclone/` (`check_compatibility.py`, `environment-gpu.yaml`, `config.template.json`, `MODEL_SETUP.md`) and are registered as **`GPU EXECUTION BLOCKED`**. Never fake generative motion transfer with keyframe animation or install CUDA deps into the CPU workspace.
- **Dependency Compatibility Matrix:** [`engines/dependency-compatibility.json`](engines/dependency-compatibility.json) tracks CPU-verified stacks (Phases 2–6 & Phase 8), isolated GPU-blocked stacks (MotionClone), and deferred GPU-heavy models (SAM 2 / MatAnyone).
- **Spatial Talking Head Composition:** Reusable parameterized 9-layer composition in `engines/remotion/src/compositions/Phase8SpatialTalkingHead.tsx` integrating Phase 5 2.5D spatial components and Phase 6 transparent WebGL2 Three.js layers (`L04` BG 3D, `L05` presenter cutout, `L06` FG 3D).
- **3D CPU Rendering:** Three.js `0.188.0` + `@react-three/fiber 9.8.2` + `@react-three/drei 10.7.9` + `@remotion/three 4.0.551` run deterministically via WebGL2 ANGLE/SwiftShader (`--gl=swangle --concurrency=1`). Never silently substitute flat CSS for a failed 3D render.
- **Redistribution Policy:** Never copy files from repositories lacking an explicit open-source license or redistribution grant (`mattypark/Motion-graphics-skill` is `BLOCKED`; `LPengYang/MotionClone` source files are not vendored).

