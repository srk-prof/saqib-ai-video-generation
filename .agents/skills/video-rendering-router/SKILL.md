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
| Full raw-footage edit + custom motion-graphics intro/overlay | **Hybrid (only when required):** Render graphic layer in Remotion **or** HyperFrames → assemble/grade/loudnorm/export in FFmpeg | Selected renderer + `ffmpeg-skill` | Only combine when real camera footage must be edited around generated motion graphics |

## Decision Shortcut

1. **Editing existing footage or audio only?** → Use **FFmpeg** (`ffmpeg-skill`). Stop.
2. **Building reusable React/TypeScript parameterized motion templates or `@remotion/captions`?** → Use **Remotion** (`remotion-video-engine`).
3. **Building HTML/CSS/SVG/Canvas animations or web-native layouts?** → Use **HyperFrames** (`hyperframes-video-engine`).
4. **Always finish** with FFprobe verification (`probe.py` / `ffprobe`) and frame visual inspection (`look.py` / `ffmpeg` snapshot).

## Permanent Guardrails

- Never combine Remotion AND HyperFrames in the same render unless the user explicitly asks to port or compare them.
- Never substitute an FFmpeg-only output for a requested Remotion or HyperFrames render.
- Default export standard: `1080×1920`, `9:16`, `30 FPS` CFR, `H.264` (`libx264`, `yuv420p`, `+faststart`), `AAC` `48 kHz` stereo when audio is present.
- Zero paid cloud rendering or external APIs without explicit user approval.
