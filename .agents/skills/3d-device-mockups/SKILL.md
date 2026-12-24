---
name: 3d-device-mockups
description: Parameterized 3D Smartphone3D, Laptop3D (animated hinged lid), and Tablet3D mockups built with Three.js r188 and @remotion/three in DeviceMockups3D.tsx.
---

# 3D Device Mockups

Backed by [`engines/remotion/src/components/three/DeviceMockups3D.tsx`](../../../engines/remotion/src/components/three/DeviceMockups3D.tsx):
- `Smartphone3D` — metallic chassis, floating rotation, `CanvasTexture` screen slot (`9:16`)
- `Laptop3D` — clamshell base + spring-animated hinged lid screen slot
- `Tablet3D` — vertical glass/metallic slab screen slot
- Screen slots accept offline `CanvasTexture` or future video textures via [`textures.ts`](../../../engines/remotion/src/components/three/textures.ts).
