---
name: advanced-motion-director
description: Creative and technical motion-graphics orchestrator for SAQIB AI VIDEO GENERATION 1.0. Routes motion tasks across spatial Remotion components, HyperFrames/GSAP, iart-ai MIT motion skills, Barty-Bart explainer/b-roll skills, CC0 SFX syncing, and FFmpeg QC.
---

# Advanced Motion Director

Orchestrates Phase 5 motion graphics workflows using verified local engines (`engines/remotion/`, `engines/hyperframes/`, `scripts/sync_sfx_cues.py`, `.agents/skills/ffmpeg-skill/`).

## Verified Component & Skill Routing

- **Art direction & principles:** [`motion-art-direction`](../motion-art-direction/SKILL.md), [`animation-principles`](../animation-principles/SKILL.md)
- **Kinetic type & captions:** [`kinetic-typography-engine`](../kinetic-typography-engine/SKILL.md) (`KineticKeyword.tsx`, `@remotion/captions`)
- **Spatial depth, cards, carousels, mockups:** [`spatial-motion-compositor`](../spatial-motion-compositor/SKILL.md) (`engines/remotion/src/components/spatial/`)
- **UI demos, cursors & CTAs:** [`animated-ui-graphics`](../animated-ui-graphics/SKILL.md) (`FloatingUiPanel.tsx`, `DeviceMockups.tsx`)
- **Timing, springs & Bézier curves:** [`professional-animation-timing`](../professional-animation-timing/SKILL.md) (`timing.ts`, `gsap 3.15.1`)
- **Speech-synced B-roll & explainers:** [`speech-synchronized-motion`](../speech-synchronized-motion/SKILL.md) (`motion-broll`, `explainer-default`/`engaging`/`high-energy`, `talking-head-b-roll`)
- **Data viz, charts, lower thirds:** [`chart-animation`](../chart-animation/SKILL.md), [`animated-infographic`](../animated-infographic/SKILL.md), [`lower-thirds`](../lower-thirds/SKILL.md)
- **SFX sync & loudness:** [`intelligent-sound-design`](../intelligent-sound-design/SKILL.md) (`scripts/sync_sfx_cues.py`, CC0 `.ogg` library)
- **QA & FFprobe:** [`motion-graphics-quality-control`](../motion-graphics-quality-control/SKILL.md) (`look.py`, `check.py`, `ffprobe`)

## Guardrails

- No paid APIs (ElevenLabs, iArt cloud, HeyGen Pro) without explicit user approval.
- Default to CPU-compatible flags (`--gl=swangle --concurrency=2`, `--no-browser-gpu --workers 2`, `libx264`).
- Note: `mattypark/Motion-graphics-skill` is **not** copied into this repo due to missing upstream license.
