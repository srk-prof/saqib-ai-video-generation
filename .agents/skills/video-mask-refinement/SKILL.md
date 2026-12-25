---
name: video-mask-refinement
description: OpenCV morphological cleanup, flood-fill hole filling, confidence thresholding, and soft boundary feathering for presenter alpha masks via refine_mask() in engines/spatial_talking_head/temporal_stabilizer.py.
---

# Video Mask Refinement

Executable function: `refine_mask()` & `fill_mask_holes()` in [`engines/spatial_talking_head/temporal_stabilizer.py`](../../../engines/spatial_talking_head/temporal_stabilizer.py).

## Operations

- Binary confidence thresholding + elliptical `MORPH_OPEN` (speckle removal) & `MORPH_CLOSE` (boundary gap sealing).
- Border flood-fill interior hole filling.
- Edge-band feathering blending hard cleaned matte with raw soft probabilities to preserve delicate edges without over-blurring interiors.
