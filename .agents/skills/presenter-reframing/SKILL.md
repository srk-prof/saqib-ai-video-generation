---
name: presenter-reframing
description: Dynamic subject scaling and left/center/right 9:16 layout positioning driven by PresenterTracker JSON metadata and compositor.py place_presenter_layer() / Remotion PresenterSideLayout.
---

# Presenter Reframing

Connects [`tracker.py`](../../../engines/spatial_talking_head/tracker.py) (`subject_center_px`, `dynamic_scale_proxy`) to:
- [`compositor.py`](../../../engines/spatial_talking_head/compositor.py) (`place_presenter_layer` — `left | center | right` with dynamic scale).
- [`Phase8SpatialTalkingHead.tsx`](../../../engines/remotion/src/compositions/Phase8SpatialTalkingHead.tsx) (`presenterLayout` prop).
- Reuses Phase 5 [`PresenterSideLayout.tsx`](../../../engines/remotion/src/components/spatial/PresenterSideLayout.tsx) and FFmpeg reframing tools (`ffmpeg-skill`).
