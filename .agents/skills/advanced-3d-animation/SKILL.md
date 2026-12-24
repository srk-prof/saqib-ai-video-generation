---
name: advanced-3d-animation
description: Deterministic frame-accurate 3D keyframe, spring, Bezier easing, stagger, and audio-driven animation integrated with Phase 5 timing.ts and Remotion useCurrentFrame().
---

# Advanced 3D Animation

Enforces **deterministic offline rendering** inside Three.js / `@remotion/three`:
- Drive all positions, rotations, scales, morph targets, and camera rigs strictly from `useCurrentFrame()`, `interpolate()`, `spring()`, and Phase 5 [`timing.ts`](../../../engines/remotion/src/components/spatial/timing.ts) (`MOTION_BEZIER`, `SPRING_PRESETS`, `staggeredSpring()`).
- Never rely on uncontrolled `useFrame((_, delta) => ...)` loops or unseeded `Math.random()`.
- Reference: [`threejs-animation`](../threejs-animation/SKILL.md).
