---
name: intelligent-graphic-placement
description: 9:16 Reels/Shorts safe-zone computation and face bounding-box collision prevention for overlays, cards, and captions via safe_zone_rect() (compositor.py) and check_graphic_occlusion_and_safezone() (qc_validator.py).
---

# Intelligent Graphic Placement

Prevents overlays and captions from covering the presenter's face or getting clipped by Instagram Reels / YouTube Shorts UI chrome.
- Safe-zone definition: `safe_zone_rect()` in [`compositor.py`](../../../engines/spatial_talking_head/compositor.py).
- Face collision check: `check_graphic_occlusion_and_safezone()` in [`qc_validator.py`](../../../engines/spatial_talking_head/qc_validator.py) flags overlap > `5%` of face bbox or placement outside safe margins.
