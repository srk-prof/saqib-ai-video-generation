---
name: temporal-mask-stabilization
description: Video-specific alpha-mask stabilization using scene-cut detection, Farneback optical-flow warping, EMA smoothing, and anti-ghosting guards via TemporalMaskStabilizer in engines/spatial_talking_head/temporal_stabilizer.py.
---

# Temporal Mask Stabilization

Executable class: `TemporalMaskStabilizer` (`StabilizerConfig`) in [`engines/spatial_talking_head/temporal_stabilizer.py`](../../../engines/spatial_talking_head/temporal_stabilizer.py).

## Key Safeguards

- **Scene-cut-aware reset:** Resets buffer immediately when frame-to-frame grayscale MAD exceeds `scene_cut_mad_threshold` (`35.0`).
- **Optical-flow alignment:** Optional downscaled Farneback flow (`cv2.calcOpticalFlowFarneback` + `cv2.remap`) aligns previous mask to current motion.
- **Anti-ghosting guard:** Boosts current mask weight (`ema_alpha`) whenever `mask_delta > motion_ghost_guard` to prevent trailing ghosts.
- **Metrics:** Reports `raw_mean_mask_mad`, `stabilized_mean_mask_mad`, and `flicker_reduction_pct`.
