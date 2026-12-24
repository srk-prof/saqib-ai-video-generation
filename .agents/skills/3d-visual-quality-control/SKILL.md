---
name: 3d-visual-quality-control
description: Automated WebGL2 backend diagnostics, determinism checks, FFprobe specs, pixel motion deltas, and visual frame inspection for Three.js video renders (tests/verify_phase6_threejs.py).
---

# 3D Visual Quality Control

Backed by [`tests/verify_phase6_threejs.py`](../../../tests/verify_phase6_threejs.py):
- Probes actual WebGL2 availability & `UNMASKED_RENDERER_WEBGL` string in headless Chromium (`--use-gl=angle --use-angle=swiftshader`).
- Verifies FFprobe specs (`h264`, `yuv420p`, `9:16`, `30 FPS` CFR, exact frame count & duration).
- Confirms genuine 3D camera/object motion via inter-frame MAD deltas.
- Inspects extracted PNG frames to verify lighting, shadows, geometry integrity, text legibility, and zero blank/black-canvas WebGL failures.
- References: [`threejs-errors-rendering`](../threejs-errors-rendering/SKILL.md), [`motion-graphics-quality-control`](../motion-graphics-quality-control/SKILL.md).
