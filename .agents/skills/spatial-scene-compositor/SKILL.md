---
name: spatial-scene-compositor
description: 9-layer Spatial Talking Head Z-order compositor (L01 studio bg through L09 VFX finish) integrating isolated presenter cutouts behind foreground 3D/2D graphics and in front of background typography/3D scenes.
---

# Spatial Scene Compositor (9-Layer Stack)

Implemented in both Python ([`compositor.py`](../../../engines/spatial_talking_head/compositor.py) `render_9layer_frame()`) and Remotion/Three.js ([`Phase8SpatialTalkingHead.tsx`](../../../engines/remotion/src/compositions/Phase8SpatialTalkingHead.tsx)):

- `L01` Studio background · `L02` Environmental shadows/depth · `L03` BG motion graphics / text behind presenter · `L04` BG 3D objects (`ThreeCanvas alpha:true`)
- `L05` **Isolated presenter cutout** + soft contact shadow
- `L06` FG 3D objects (`ThreeCanvas alpha:true`) · `L07` FG motion graphics & cursor · `L08` Kinetic captions (safe-zone) · `L09` Final vignette/grade overlays
