---
name: cpu-3d-optimization
description: CPU/SwiftShader performance tuning for Three.js offline renders on 4-vCPU cloud VMs (low-poly budgets, 512px shadow maps, concurrency 1-2, offline CanvasTextures, minimal post-processing).
---

# CPU 3D Optimization

Guidelines verified on the 4-vCPU / 15 GiB RAM / no-GPU cloud VM:
- Start smoke tests at `540×960` before scaling final deliverables to `1080×1920`.
- Keep `--concurrency=1` or `2` with `--gl=swangle` to avoid multiple SwiftShader contexts thrashing CPU/RAM.
- Limit shadow maps to `512×512` (max `1024×1024` for final hero frames); avoid expensive multi-pass transmission/bloom shaders on CPU.
- Prefer offline `CanvasTexture` and low-segment primitives (`torusKnot` `64×12`, planes/boxes).
- Always dispose dynamically created textures/geometries on unmount.
- References: [`threejs-performance`](../threejs-performance/SKILL.md), [`threejs-errors-performance`](../threejs-errors-performance/SKILL.md).
