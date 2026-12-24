---
name: hyperframes-video-engine
description: Local CPU-compatible HTML/CSS/JS video rendering engine powered by HyperFrames 0.10.69 (engines/hyperframes/). Use for HTML/CSS/SVG/GSAP/canvas-driven motion graphics, web-native typography, UI animations, slides, and deterministic headless-Chromium MP4 rendering without paid cloud APIs.
---

# HyperFrames Video Engine (`heygen-com/hyperframes`)

Local HTML/CSS/JavaScript-to-MP4 video renderer configured inside [`engines/hyperframes/`](../../../engines/hyperframes/) (`hyperframes@0.10.69`, Apache-2.0 License, pinned upstream commit `cd1bfe68fc511ee5f900e29a31ac9a7f65933fc9`).

## Licensing Summary

- **License:** Apache License 2.0 (preserved verbatim in [`LICENSE`](LICENSE)).
- **Cost:** Strictly local CLI rendering — **no paid cloud rendering or HeyGen Studio Pro APIs** used without explicit user approval.

## Hardware-Aware CPU Configuration

- Run with `--no-browser-gpu` on CPU-only Linux VMs (no CUDA/GPU required).
- Keep `--workers 2` on 4 vCPU / 15 GiB RAM cloud environments.
- Headless browser: `chrome-headless-shell` downloaded into local Puppeteer/HyperFrames cache (never committed to Git).
- Telemetry remains disabled in this region by default; do not run `hyperframes telemetry enable`.

## Core Commands (Run from `engines/hyperframes/`)

```bash
# Check CLI version
node_modules/.bin/hyperframes --version

# Run official environment diagnostics
node_modules/.bin/hyperframes doctor

# Lint / check an HTML composition project folder before rendering
node_modules/.bin/hyperframes check smoke --json

# Render 2-second smoke test (CPU mode, no browser GPU, H.264 MP4)
node_modules/.bin/hyperframes render smoke \
  -o ../../exports/smoke_hyperframes_2s_1080x1920_30fps.mp4 \
  --fps 30 --workers 2 --no-browser-gpu
```

## Companion Official HyperFrames Skills

Integrated under `.agents/skills/`:
- [`hyperframes`](../hyperframes/SKILL.md) — composition format, safe areas, animation & review rules
- [`hyperframes-cli`](../hyperframes-cli/SKILL.md) — complete CLI reference (`render`, `check`, `snapshot`, `doctor`)

## Rules

- Always verify rendered MP4 files with `ffprobe` and visual frame inspection.
- Do not enable paid HeyGen cloud models/APIs or telemetry without explicit user approval.
- Avoid unseeded `Math.random()`, `Date.now()`, network fetches, or infinite CSS animations inside compositions.
- Never substitute FFmpeg-only output for a failed HyperFrames render.
