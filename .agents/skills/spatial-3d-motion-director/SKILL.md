---
name: spatial-3d-motion-director
description: Coordinates genuine WebGL2 Three.js foreground/background layers (L04 & L06) with isolated presenter cutouts (L05) reusing Phase 6 components (CurvedCardCarousel3D, DeviceMockups3D, AudioWaveform3D, LightingRig, DeterministicCameraRig).
---

# Spatial 3D Motion Director

Combines Phase 6 Three.js components (`engines/remotion/src/components/three/`) with Phase 8's dual transparent `ThreeCanvas` architecture in [`Phase8SpatialTalkingHead.tsx`](../../../engines/remotion/src/compositions/Phase8SpatialTalkingHead.tsx).

- Background 3D (`L04`): `CurvedCardCarousel3D` behind presenter.
- Foreground 3D (`L06`): `Smartphone3D`, `FloatingMediaCard3D`, `AudioWaveform3D` in front of presenter.
- CPU render flag: `--gl=swangle --concurrency=1` (verified SwiftShader WebGL2). Never fake 3D with flat CSS when 3D is requested.
