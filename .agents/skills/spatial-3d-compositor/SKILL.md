---
name: spatial-3d-compositor
description: Reusable 3D spatial talking-head foundation with FloatingMediaCard3D, CurvedCardCarousel3D, AudioWaveform3D, and occlusion-ready PresenterSlot3D placeholder interfaces for future Phase 8 alpha masks.
---

# Spatial 3D Compositor

Backed by [`engines/remotion/src/components/three/`](../../../engines/remotion/src/components/three/index.ts):
- `FloatingMediaCard3D` & `CurvedCardCarousel3D` (`SpatialCards3D.tsx`)
- `AudioWaveform3D` & `PresenterSlot3D` (`AudioWaveform3D.tsx`) — left/center/right occlusion-ready planes prepared for Phase 8 segmentation/alpha masks (`ThreeDPresenterSlotConfig`)
- Smoke test composition: [`Phase6SmokeTest.tsx`](../../../engines/remotion/src/compositions/Phase6SmokeTest.tsx)
- Heavyweight human segmentation models remain deferred to Phase 8.
