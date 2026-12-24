---
name: threejs-video-textures
description: Safe SRGB CanvasTexture and VideoTexture utilities with cleanup disposal for offline Remotion and Three.js r188 rendering (engines/remotion/src/components/three/textures.ts).
---

# Three.js Video & Canvas Textures

Backed by [`engines/remotion/src/components/three/textures.ts`](../../../engines/remotion/src/components/three/textures.ts):
- `useCanvasLabelTexture()` — generates deterministic offline `THREE.CanvasTexture` labels/UI surfaces with automatic `.dispose()` cleanup and `SRGBColorSpace`.
- `configureVideoTexture()` — configures `THREE.VideoTexture` with `SRGBColorSpace` and linear filters. For offline frame-exact video textures in Remotion, pair with `@remotion/three`'s `useVideoTexture()` or decoded frame canvases.
- Reference: [`threejs-textures`](../threejs-textures/SKILL.md).
