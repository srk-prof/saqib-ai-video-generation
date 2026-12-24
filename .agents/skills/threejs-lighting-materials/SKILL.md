---
name: threejs-lighting-materials
description: CPU-compatible Three.js lighting rigs (ambient, hemisphere, key, rim, point, soft shadow floor) and PBR/metallic/clearcoat/glass-like materials via LightingRig.tsx.
---

# Three.js Lighting & Materials

Backed by [`engines/remotion/src/components/three/LightingRig.tsx`](../../../engines/remotion/src/components/three/LightingRig.tsx):
- Presets: `dark-cinema`, `cyan-indigo`, `studio-soft`
- Lightweight `shadow-mapSize={[512, 512]}` for fast CPU SwiftShader rendering (scale up to `1024`/`2048` on GPU hosts)
- References: [`threejs-lighting`](../threejs-lighting/SKILL.md), [`threejs-materials`](../threejs-materials/SKILL.md), [`threejs-impl-shadows`](../threejs-impl-shadows/SKILL.md)
