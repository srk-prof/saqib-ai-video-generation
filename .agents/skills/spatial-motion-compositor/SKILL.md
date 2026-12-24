---
name: spatial-motion-compositor
description: Reusable 2.5D spatial compositing foundation for talking-head videos using SpatialScene, FloatingMediaCard, PerspectiveCarousel, PresenterSideLayout, parallax depth, soft shadows, and future segmentation/3D slots.
---

# Spatial Motion Compositor

Backed by verified Remotion TypeScript components in [`engines/remotion/src/components/spatial/`](../../../engines/remotion/src/components/spatial/index.ts):
- `SpatialScene.tsx` — background / mid / foreground parallax layers with CSS `perspective`
- `FloatingMediaCard.tsx` — tilted glassmorphic cards with soft shadow, spring entrance, velocity blur
- `PerspectiveCarousel.tsx` — rotating depth-sorted 3D card carousel
- `PresenterSideLayout.tsx` — side-by-side layout using `PresenterMaskLayer` interface
- `types.ts` — typed interfaces prepared for future segmentation mattes, `BodyTrackPoint` streams, and `ThreeDLayerSlot` (Phase 6+)

Smoke test composition: [`engines/remotion/src/compositions/Phase5SmokeTest.tsx`](../../../engines/remotion/src/compositions/Phase5SmokeTest.tsx).
Note: Heavyweight segmentation models (SAM 2, MotionClone) are intentionally deferred.
