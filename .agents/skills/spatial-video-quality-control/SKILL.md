---
name: spatial-video-quality-control
description: Automated Spatial Talking Head QC validator detecting missing/flickering masks, tracking dropouts/jitter, ghosting proxies, face occlusion, unsafe placement, frozen frames, A/V sync drift, and audio clipping (qc_validator.py).
---

# Spatial Video Quality Control

Executable module: [`engines/spatial_talking_head/qc_validator.py`](../../../engines/spatial_talking_head/qc_validator.py).

- `check_mask_series()` — missing masks, coverage bounds, flicker MAD, soft-alpha ghosting proxy.
- `check_tracking_stability()` — dropout ratio & bbox center jump jitter.
- `check_graphic_occlusion_and_safezone()` — 9:16 UI safe zone + face bbox overlap.
- `check_video_output()` — FFprobe codec/pix_fmt/resolution/fps, A/V sync drift, OpenCV motion delta.

Always reports automated metrics separately from subjective human visual quality assessment.
