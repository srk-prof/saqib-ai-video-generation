---
name: advanced-motion-router
description: Hardware-aware motion engine router selecting between Three.js (programmatic 3D), Remotion (frame-accurate React motion), HyperFrames (HTML/CSS/GSAP motion graphics), FFmpeg (video/audio processing), and MotionClone (GPU-only generative motion transfer). Blocks unavailable GPU engines automatically and prevents faking generative inference with keyframe animation.
---

# Advanced Motion Router

Routes every motion, animation, and generative video request to the **single best available, hardware-compatible engine** in **SAQIB AI VIDEO GENERATION 1.0**. Works alongside [`video-rendering-router`](../video-rendering-router/SKILL.md) (which handles base rendering selection) and [`motionclone-generation-director`](../motionclone-generation-director/SKILL.md) (which enforces MotionClone's GPU gate).

## Routing Matrix

| Request Type | Selected Engine | Status on Current CPU-Only VM | Skill |
| --- | --- | --- | --- |
| Genuine 3D scenes, camera orbits, 3D mockups, curved carousels, shaders, video textures | **Three.js + `@remotion/three`** | `VERIFIED` (`--gl=swangle`) | [`threejs-scene-director`](../threejs-scene-director/SKILL.md) |
| Frame-accurate programmatic React animation, kinetic typography, parameterized 2.5D spatial cards, `@remotion/captions`, Lottie/SVG | **Remotion** | `VERIFIED` | [`remotion-video-engine`](../remotion-video-engine/SKILL.md) |
| HTML/CSS/SVG/GSAP/Canvas web-native motion graphics, standalone editable compositions, UI cards | **HyperFrames** | `VERIFIED` | [`hyperframes-video-engine`](../hyperframes-video-engine/SKILL.md) |
| Video cutting, silence removal, trimming, merging, color grading, LUTs, audio loudness (`-14 LUFS`), subtitle burn-in, QC | **FFmpeg** | `VERIFIED` | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) |
| Reference-based generative AI motion transfer (diffusion camera/object motion transfer, T2V/I2V motion guidance) | **MotionClone** | **`GPU EXECUTION BLOCKED`** | [`motionclone-generation-director`](../motionclone-generation-director/SKILL.md) |

## Hardware-Gated Decision Flow

1. **Does the user request generative reference-based motion transfer (MotionClone / AnimateDiff / diffusion)?**
   - Run `python3 engines/motionclone/check_compatibility.py`.
   - If `status == "GPU EXECUTION BLOCKED"`: **DO NOT auto-select MotionClone.** Stop and report the exact blocker list (missing CUDA GPU, VRAM, isolated Python `3.11.3` env). Only if the user explicitly agrees to a non-generative alternative, offer Three.js / Remotion / HyperFrames and label it clearly as **deterministic keyframe/procedural animation — NOT MotionClone inference**.
2. **Does the task require genuine 3D geometry, depth, cameras, lighting, or shaders?** → **Three.js + `@remotion/three`**.
3. **Does the task require frame-accurate React templates, spatial 2.5D talking-head layouts, or word-timed captions?** → **Remotion**.
4. **Does the task require HTML/CSS/SVG/GSAP web-native motion graphics?** → **HyperFrames**.
5. **Does the task require footage editing, audio mastering, or final delivery QC?** → **FFmpeg**.
6. **Need additional specialized skills or Phase 8 candidates?** → Query [`video-skills-discovery`](../video-skills-discovery/SKILL.md) (`scripts/discover_video_skills.py`).

## Non-Negotiable Rules

- Never auto-select an engine whose registry status is `GPU EXECUTION BLOCKED` or `BLOCKED`.
- Never present conventional keyframe, CSS, or Three.js procedural animation as successful MotionClone AI inference.
- Never silently substitute flat CSS for a failed Three.js 3D render.
- Always verify real output using `ffprobe` and frame inspection.
