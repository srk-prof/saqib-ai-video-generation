---
name: video-rendering-router
description: Unified rendering router for SAQIB AI VIDEO GENERATION 1.0. Selects the single best local engine among FFmpeg (ffmpeg-skill), Remotion (remotion-video-engine), and HyperFrames (hyperframes-video-engine) without combining multiple engines unnecessarily.
---

# Video Rendering Router (`FFmpeg` vs `Remotion` vs `HyperFrames`)

Routes every video task to the **single most appropriate local CPU-compatible engine** in **SAQIB AI VIDEO GENERATION 1.0**. Do **not** chain multiple rendering engines when one handles the task cleanly.

## Engine Selection Matrix

| Task Type | Selected Engine | Skill to Invoke | Rationale |
| --- | --- | --- | --- |
| Cutting, trimming, silence removal, jump cuts, joining | **FFmpeg** | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) | Direct stream editing & lossless cuts; fastest |
| Audio cleanup, mixing, EBU R128 loudness (`-14 LUFS`), voice sync | **FFmpeg** | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) | Native precision DSP (`loudnorm`, filters) |
| Color correction, `.cube` 3D LUT grading, HDR→SDR, resizing/padding | **FFmpeg** | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) | Native pixel filters & codec control |
| Simple SRT/ASS subtitle burn-in or soft subtitle muxing | **FFmpeg** | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) | Fast `libass` / `mov_text` pass |
| Platform compliance checks (`check.py`), probing (`probe.py`), contact sheets (`look.py`) | **FFmpeg** | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) | Mandatory final verification step |
| Parameterized React video templates, reusable components, TypeScript state | **Remotion** | [`remotion-video-engine`](../remotion-video-engine/SKILL.md) | Type-safe React compositions, `defaultProps`, batch rendering |
| Complex kinetic typography, animated React captions (`@remotion/captions`), data visualizations driven by JS/TS arrays | **Remotion** | [`remotion-video-engine`](../remotion-video-engine/SKILL.md) | Spring physics, frame-accurate React hooks |
| HTML/CSS/SVG/Canvas web-native animations, UI mockups, website-style motion | **HyperFrames** | [`hyperframes-video-engine`](../hyperframes-video-engine/SKILL.md) | Direct HTML/CSS fidelity, Apache-2.0, zero React boilerplate |
| Quick web-styled cards, slideshows, SVG/CSS transitions, single-file editable compositions | **HyperFrames** | [`hyperframes-video-engine`](../hyperframes-video-engine/SKILL.md) | Lightweight standalone HTML project editable in browser |
| Genuine 3D scenes, orbiting cameras, 3D device mockups, curved 3D carousels, PBR lighting/shadows, video textures | **Three.js + Remotion** | [`threejs-scene-director`](../threejs-scene-director/SKILL.md) / [`remotion-three-renderer`](../remotion-three-renderer/SKILL.md) | Real WebGL2 `ThreeCanvas` (`--gl=swangle` on CPU); never fake 3D with flat CSS when 3D is requested |
| Full raw-footage edit + custom motion-graphics intro/overlay | **Hybrid (only when required):** Render graphic layer in Remotion/Three.js **or** HyperFrames → assemble/grade/loudnorm/export in FFmpeg | Selected renderer + `ffmpeg-skill` | Only combine when real camera footage must be edited around generated motion graphics |
| Reference-based generative AI motion transfer (diffusion T2V/I2V) | **MotionClone (`GPU EXECUTION BLOCKED` on CPU-only VM)** | [`motionclone-generation-director`](../motionclone-generation-director/SKILL.md) / [`advanced-motion-router`](../advanced-motion-router/SKILL.md) | Hardware-gated via `check_compatibility.py`; never auto-selected on CPU and never faked with keyframes |
| Talking-head video with presenter segmentation, tracking, text-behind-presenter, and 9-layer 2D/3D occlusion | **Spatial Talking Head Engine (MediaPipe + Rembg + Remotion + Three.js + FFmpeg)** | [`spatial-talking-head-director`](../spatial-talking-head-director/SKILL.md) | CPU-compatible local segmentation (`selfie_segmenter.tflite` / `u2netp`) + dual transparent `ThreeCanvas` (`--gl=swangle`) |

## Decision Shortcut

1. **Editing existing footage or audio only?** → Use **FFmpeg** (`ffmpeg-skill`). Stop.
2. **Spatial talking-head edit with background removal, tracking & occlusion?** → Use [`spatial-talking-head-director`](../spatial-talking-head-director/SKILL.md).
3. **Generative diffusion motion transfer (MotionClone)?** → Defer to [`advanced-motion-router`](../advanced-motion-router/SKILL.md) and run `python3 engines/motionclone/check_compatibility.py`; block on CPU-only hosts.
4. **Genuine 3D scenes, cameras, mockups, lighting, or shaders?** → Use **Three.js + `@remotion/three`** (`threejs-scene-director`).
5. **Building reusable React/TypeScript parameterized motion templates or `@remotion/captions`?** → Use **Remotion** (`remotion-video-engine`).
6. **Building HTML/CSS/SVG/Canvas animations or web-native layouts?** → Use **HyperFrames** (`hyperframes-video-engine`).
7. **Searching for additional skills or candidates?** → Use [`video-skills-discovery`](../video-skills-discovery/SKILL.md).
8. **Always finish** with FFprobe verification (`probe.py` / `ffprobe`) and frame visual inspection (`look.py` / `ffmpeg` snapshot).

## Permanent Guardrails

- Never combine Remotion AND HyperFrames in the same render unless the user explicitly asks to port or compare them.
- Never silently replace a failed Three.js 3D render with flat CSS animation, never present keyframe animation as MotionClone inference, and never substitute FFmpeg-only output for a requested Remotion or HyperFrames render.
- Never auto-select an unavailable or `GPU EXECUTION BLOCKED` engine.
- Report software WebGL (`SwiftShader` / `swangle`) limitations honestly.
- Default export standard: `1080×1920`, `9:16`, `30 FPS` CFR, `H.264` (`libx264`, `yuv420p`, `+faststart`), `AAC` `48 kHz` stereo when audio is present.
- Zero paid cloud rendering or external APIs without explicit user approval.
