---
name: remotion-video-engine
description: Local CPU-compatible programmatic React video rendering engine powered by Remotion 4.0.551 (engines/remotion/). Use for React-based motion graphics, kinetic typography, parameterized Reels/Shorts templates, data-driven animations, animated captions, and audio-synced compositions.
---

# Remotion Video Engine (`remotion-dev/remotion`)

Local programmatic React video renderer configured inside [`engines/remotion/`](../../../engines/remotion/) (`remotion@4.0.551`, `@remotion/cli@4.0.551`, `@remotion/renderer@4.0.551`, `@remotion/bundler@4.0.551`, `@remotion/captions@4.0.551`, React `19.1.0`, TypeScript `5.8.3`).

## Licensing Summary

See [`LICENSE.md`](LICENSE.md) (preserved verbatim from upstream `remotion-dev/remotion` commit `455b9cc2ed933e8acc85f79c02adf0abcd83dd67`).

- **Free License:** Individuals, non-profits, evaluation, and for-profit organizations with **≤ 3 employees** (including commercial video creation).
- **Company License:** Required for for-profit organizations with **> 3 employees**.

## Hardware-Aware CPU Configuration

Configured in [`engines/remotion/remotion.config.ts`](../../../engines/remotion/remotion.config.ts):

- `Config.setChromiumOpenGlRenderer('swangle')` (software WebGL/OpenGL — no CUDA GPU required)
- `Config.setConcurrency(2)` (tuned for 4 vCPU / 15 GiB RAM cloud VM)
- `Config.setVideoImageFormat('jpeg')`
- Browser: Chrome Headless Shell managed by `remotion browser ensure` (`engines/remotion/node_modules/.remotion/`, gitignored)

## Core Commands (Run from `engines/remotion/`)

```bash
# Validate installed Remotion package versions
node_modules/.bin/remotion versions

# Ensure local headless browser is available
node_modules/.bin/remotion browser ensure

# List registered compositions
node_modules/.bin/remotion compositions src/index.ts

# Render 2-second smoke test (1080×1920, 30 FPS, H.264, yuv420p)
npm run render:smoke

# Render custom composition with JSON props
node_modules/.bin/remotion render src/index.ts VerticalTemplate ../../exports/out.mp4 \
  --props='{"eyebrow":"SAQIB AI","title":"HELLO","subtitle":"VERTICAL 9:16"}' \
  --codec=h264 --pixel-format=yuv420p --concurrency=2 --gl=swangle
```

## Registered Starter Compositions

- `SmokeTest` (`60` frames, `2.0s`, `1080×1920`, `30 FPS`) — [`src/compositions/SmokeTest.tsx`](../../../engines/remotion/src/compositions/SmokeTest.tsx)
- `VerticalTemplate` (`90` frames, `3.0s`, `1080×1920`, `30 FPS`) — [`src/compositions/VerticalTemplate.tsx`](../../../engines/remotion/src/compositions/VerticalTemplate.tsx)

## Companion Official Remotion Skills

Integrated under `.agents/skills/`:
- [`remotion-best-practices`](../remotion-best-practices/SKILL.md)
- [`remotion-captions`](../remotion-captions/SKILL.md)
- [`remotion-create`](../remotion-create/SKILL.md)
- [`remotion-render`](../remotion-render/SKILL.md)

## Rules

- Always verify rendered MP4 files with `ffprobe` and visual frame inspection.
- Do not use paid Remotion Lambda / Cloud Run rendering without explicit user approval.
- Never substitute FFmpeg-only output for a failed Remotion render.
