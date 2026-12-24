# SAQIB AI VIDEO GENERATION 1.0 — Phase 3 Rendering Engine Report

**Date:** 2026-12-24  
**Repository:** `srk-prof/saqib-ai-video-generation`  
**Phase:** 3.0 — Remotion & HyperFrames Integration  
**Registry Progress:** **6 / 15** external repositories integrated & verified (`9` remaining)  
**Scope:** Installation, skill integration, routing, and minimal 2-second technical smoke tests only. No reference analysis, training, or production videos created.

---

## 1. Environment Compatibility Check (CPU-Only)

| Component | Verified Value / Status |
| --- | --- |
| **Node.js / npm** | `v22.23.5` / `12.2.2` |
| **CPU / RAM / Disk** | `4 vCPUs` (`Intel Xeon @ 2.00GHz`), `15 GiB` RAM (`14 GiB` available), `82 GiB` disk free |
| **FFmpeg / FFprobe** | `6.1.1-3ubuntu5` |
| **System Browser** | `/usr/bin/google-chrome` (`158.0.8127.36`) |
| **Remotion Headless Shell** | `chrome-headless-shell 158.0.8127.2` (managed in `engines/remotion/node_modules/.remotion/`, gitignored) |
| **HyperFrames Headless Shell** | Auto-downloaded `chrome-headless-shell` during first render (software GPU mode) |
| **Linux Browser Libs (`t64`)** | All required OK: `libnss3`, `libnspr4`, `libatk1.0-0t64`, `libatk-bridge2.0-0t64`, `libcups2t64`, `libatspi2.0-0t64`, `libdrm2`, `libxkbcommon0`, `libxcomposite1`, `libxdamage1`, `libxfixes3`, `libxrandr2`, `libgbm1`, `libasound2t64`, `libpango-1.0-0`, `libpangocairo-1.0-0`, `libcairo2`, `libgtk-3-0t64` |
| **GPU / CUDA** | Unavailable (CPU-only; configured with `--gl=swangle` / `--no-browser-gpu` and concurrency `2`) |

---

## 2. Installed Repositories & Licensing

| # | Repository | Version / Tag | Pinned Commit SHA | License | Workspace | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | `remotion-dev/remotion` | `v4.0.551` | `455b9cc2ed933e8acc85f79c02adf0abcd83dd67` | Remotion License (Free for individuals, ≤3-employee orgs, non-profits, eval; Company License for >3 employees) | `engines/remotion/` | **Installed & Verified** |
| 6 | `heygen-com/hyperframes` | `v0.10.69` | `cd1bfe68fc511ee5f900e29a31ac9a7f65933fc9` | Apache License 2.0 | `engines/hyperframes/` | **Installed & Verified** |

Upstream licenses are preserved verbatim inside `engines/remotion/LICENSE.md`, `engines/hyperframes/LICENSE`, `.agents/skills/remotion-video-engine/LICENSE.md`, and `.agents/skills/hyperframes-video-engine/LICENSE`. No paid cloud rendering (Remotion Lambda / Cloud Run / HeyGen Studio Pro) or external paid APIs were enabled. HyperFrames telemetry remains disabled.

---

## 3. Integrated Packages & Versions

### Remotion (`engines/remotion/`)
- Exact npm dependencies (`package-lock.json` committed): `remotion@4.0.551`, `@remotion/cli@4.0.551`, `@remotion/renderer@4.0.551`, `@remotion/bundler@4.0.551`, `@remotion/captions@4.0.551`, `react@19.1.0`, `react-dom@19.1.0`, `typescript@5.8.3`, `@types/react@19.1.2`
- `remotion versions`: **All 24 `@remotion/*` packages aligned on `4.0.551` (`zod@4.6.7`).**
- `esbuild`: `0.28.1` (working binary verified)
- Starter compositions: `SmokeTest` (`60` frames, `2.0s`, `1080×1920`, `30 FPS`) and reusable parameterized `VerticalTemplate` (`90` frames, `3.0s`, `1080×1920`, `30 FPS`)

### HyperFrames (`engines/hyperframes/`)
- Exact npm dependency (`package-lock.json` committed): `hyperframes@0.10.69`
- Note: `@hyperframes/cli` is the monorepo internal workspace name; the published npm package is `hyperframes`.
- `esbuild`: `0.28.2`
- `hyperframes doctor`: **Required checks passed** (2 optional local fallbacks not installed: Kokoro TTS, MusicGen).
- Starter composition: `engines/hyperframes/smoke/index.html` (self-contained deterministic `2.0s`, `1080×1920`, `30 FPS`, zero external network fetches)

---

## 4. Antigravity Skills & Official Upstream Skills (`.agents/skills/`)

### Phase 3 Custom & Router Skills
- `.agents/skills/remotion-video-engine/` — local Remotion engine docs, CPU config, licensing, CLI commands
- `.agents/skills/hyperframes-video-engine/` — local HyperFrames engine docs, CPU config, licensing, CLI commands
- `.agents/skills/video-rendering-router/` — unified routing matrix selecting cleanly between **FFmpeg**, **Remotion**, and **HyperFrames**

### Integrated Official Upstream Skills
- **From `remotion-dev/remotion/packages/skills/skills/`** (4 of 14 discovered skills integrated; others such as `remotion-saas`, `remotion-maps`, `remotion-docs`, `remotion-upgrade` intentionally omitted to keep `.agents/skills/` focused):
  - `remotion-best-practices`
  - `remotion-captions`
  - `remotion-create`
  - `remotion-render`
- **From `heygen-com/hyperframes/skills/`** (2 of 10 discovered skills integrated; community/figma/reverse-video/slideshow skills left on-demand):
  - `hyperframes`
  - `hyperframes-cli`

---

## 5. Minimal Smoke Test Results & FFprobe Validation

Machine-readable evidence saved in [`reports/phase3-tests.json`](phase3-tests.json), [`reports/phase3-remotion-ffprobe.json`](phase3-remotion-ffprobe.json), and [`reports/phase3-hyperframes-ffprobe.json`](phase3-hyperframes-ffprobe.json).

| Check | Remotion (`4.0.551`) | HyperFrames (`0.10.69`) |
| --- | --- | --- |
| CLI check | PASS (`remotion versions` + `compositions`) | PASS (`--version`, `doctor`, `check smoke`: 0 errors, 0 warnings) |
| Browser check | PASS (`chrome-headless-shell 158.0.8127.2`) | PASS (`chrome-headless-shell` downloaded & launched) |
| Output MP4 | `exports/smoke_remotion_2s_1080x1920_30fps.mp4` | `exports/smoke_hyperframes_2s_1080x1920_30fps.mp4` |
| File size | `314,011 bytes` (`307 KB`) | `570,282 bytes` (`557 KB`) |
| Resolution / AR | `1080×1920` (`9:16`) | `1080×1920` (`9:16`) |
| Frame rate / Count | `30.0 FPS` CFR, `60` frames | `30.0 FPS` CFR, `60` frames |
| Duration | `2.000 s` | `2.000 s` |
| Video codec / Pix fmt | `h264` / `yuv420p` | `h264` / `yuv420p` |
| Motion delta (`0.25s→1.00s`, `1.00s→1.65s`) | `MADs = [1.099, 1.079]`, `max_d23 = 208.0` | `MADs = [3.954, 0.355]`, `max_d23 = 192.0` |
| Render mode / time | CPU `--gl=swangle --concurrency=2` (~15s render after 28s initial bundle) | CPU `--no-browser-gpu --workers 2` (`7.9s` render) |
| Visual inspection | PASS (`remotion_1.00s.png` crisp rotating square, typography & bar) | PASS (`0.25s`, `1.00s`, `1.65s` rotating arc & progressing bar) |

---

## 6. Limitations & Notes

1. **CPU-only rendering:** Software OpenGL (`--gl=swangle` for Remotion, `--no-browser-gpu` for HyperFrames) works cleanly for 2D/UI/CSS/SVG motion graphics; heavy WebGL/3D shaders will render slower than GPU hosts.
2. **Remotion licensing note:** Free for individuals, non-profits, evaluation, and organizations with ≤3 employees. Confirm eligibility before commercial deployment in larger teams.
3. **HyperFrames `npm` warning:** `npm 12` reported `esbuild` postinstall script blocked by `allowScripts`; the prebuilt `@esbuild/linux-x64` binary works cleanly without requiring postinstall script execution.
4. **HyperFrames CLI takes a project folder:** Pass `smoke`, not `smoke/index.html`, to `hyperframes check` and `hyperframes render`.
5. **No audio in smoke tests:** Both 2-second visual smoke tests are intentionally silent (`audio_none` info notice from `hyperframes check`). Audio muxing and `-14 LUFS` normalization remain handled by Phase 2 (`ffmpeg-skill`).

---

## 7. Readiness for Phase 4

Phase 3 is complete, verified with real tool execution, FFprobe, and visual frame inspection. The repository is ready for **Phase 4** (with **6 / 15** external repositories integrated and **9** remaining).
