---
name: cinematic-3d-camera
description: Deterministic perspective/orthographic camera orbit, dolly, zoom, and target animation using DeterministicCameraRig (engines/remotion/src/components/three/camera.tsx) driven by Remotion frame timing.
---

# Cinematic 3D Camera

Backed by [`engines/remotion/src/components/three/camera.tsx`](../../../engines/remotion/src/components/three/camera.tsx):
- Supports `mode="orbit"`, `mode="dolly"`, and `mode="static"` with `orbitRadius`, `orbitStartAngle`, `orbitEndAngle`, `heightStart`, `heightEnd`, `dollyZStart`, `dollyZEnd`, and `target`.
- Uses `MOTION_BEZIER.smooth` + `useCurrentFrame()` — never real-time `useFrame` delta clocks.
- Pair with [`threejs-fundamentals`](../threejs-fundamentals/SKILL.md) and [`threejs-core-math`](../threejs-core-math/SKILL.md).
