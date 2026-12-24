---
name: remotion-three-renderer
description: Executes @remotion/three 4.0.551 ThreeCanvas renders using software WebGL2 (--gl=swangle, SwiftShader) on CPU-only Linux hosts with exact React 19 / R3F v9 compatibility.
---

# Remotion Three.js Renderer

Configured in [`engines/remotion/`](../../../engines/remotion/):
- Exact versions: `remotion 4.0.551`, `@remotion/three 4.0.551`, `three 0.188.0`, `@react-three/fiber 9.8.2`, `@react-three/drei 10.7.9`, `react 19.1.0`
- Smoke render command (from `engines/remotion/`):
  ```bash
  ./node_modules/.bin/remotion render src/index.ts Phase6SmokeTest \
    ../../exports/smoke_phase6_threejs_2p5s_540x960_30fps.mp4 \
    --codec=h264 --pixel-format=yuv420p --concurrency=1 --gl=swangle
  ```
- Pass `--gl=swangle` on CPU-only Linux hosts; WebGL2 runs via ANGLE/SwiftShader software renderer.
- Never substitute flat CSS animation when a genuine Three.js render fails.
