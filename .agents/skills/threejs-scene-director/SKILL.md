---
name: threejs-scene-director
description: Master orchestrator for genuine Three.js / React Three Fiber / @remotion/three 3D video scenes in SAQIB AI VIDEO GENERATION 1.0. Routes tasks across camera rigs, lighting, device mockups, spatial carousels, video textures, CPU optimization, and 3D QC.
---

# Three.js Scene Director

Coordinates **genuine WebGL2 / Three.js r188** scenes rendered deterministically inside [`engines/remotion/`](../../../engines/remotion/) via `@remotion/three 4.0.551`, `@react-three/fiber 9.8.2`, and `@react-three/drei 10.7.9`.

## Sub-Skills & Verified Components

- Camera rigs: [`cinematic-3d-camera`](../cinematic-3d-camera/SKILL.md) (`camera.tsx`)
- Lighting & PBR materials: [`threejs-lighting-materials`](../threejs-lighting-materials/SKILL.md) (`LightingRig.tsx`)
- 3D device mockups: [`3d-device-mockups`](../3d-device-mockups/SKILL.md) (`DeviceMockups3D.tsx`)
- Spatial 3D carousels & cards: [`spatial-3d-compositor`](../spatial-3d-compositor/SKILL.md) (`SpatialCards3D.tsx`, `PresenterSlot3D`)
- Textures & video surfaces: [`threejs-video-textures`](../threejs-video-textures/SKILL.md) (`textures.ts`)
- Deterministic animation: [`advanced-3d-animation`](../advanced-3d-animation/SKILL.md) (`useCurrentFrame()` + `MOTION_BEZIER`)
- Rendering pipeline: [`remotion-three-renderer`](../remotion-three-renderer/SKILL.md) (`ThreeCanvas`, `--gl=swangle`)
- CPU optimization: [`cpu-3d-optimization`](../cpu-3d-optimization/SKILL.md)
- QC & FFprobe: [`3d-visual-quality-control`](../3d-visual-quality-control/SKILL.md) (`tests/verify_phase6_threejs.py`)

Upstream reference skills: `threejs-fundamentals`, `threejs-react-three-fiber`, `threejs-impl-drei`, `threejs-agents-scene-builder`. Never silently substitute flat CSS animation for a requested 3D render.
