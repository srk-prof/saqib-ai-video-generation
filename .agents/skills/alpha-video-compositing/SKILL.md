---
name: alpha-video-compositing
description: Alpha-capable intermediate export (RGBA PNG sequence, VP9 yuva420p WebM) and straight-alpha multilayer compositing before final H.264 yuv420p MP4 flattening (engines/spatial_talking_head/compositor.py).
---

# Alpha Video Compositing

Executable helpers in [`engines/spatial_talking_head/compositor.py`](../../../engines/spatial_talking_head/compositor.py):
- `alpha_composite_rgba()` — straight-alpha BGRA overlay onto BGR canvas.
- `encode_alpha_webm()` — VP9 `yuva420p` alpha-capable intermediate WebM export (`-auto-alt-ref 0`).
- `encode_final_mp4()` — final flattened H.264 `libx264` `yuv420p` `+faststart` MP4 with `AAC` `48 kHz` stereo.

Never flatten intermediate presenter cutouts to H.264 MP4 before final compositing.
