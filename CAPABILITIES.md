# CAPABILITIES MATRIX — SAQIB AI VIDEO GENERATION 1.0

Strict status labels: `VERIFIED` · `PARTIALLY COMPATIBLE` · `REGISTERED` · `GPU EXECUTION BLOCKED` · `BLOCKED` · `NOT IMPLEMENTED` · `INSTALLED BUT UNTESTED` · `FAILED`.

## 1. Original Repositories & Phase 7 Additions (`engines/registry.json`)

| # | Repository | Phase | Version / Commit | License | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | `yt-dlp/yt-dlp` | 2 | `2026.12.12` (`525b8ebc`) | Unlicense | `VERIFIED` |
| 2 | `openai/whisper` | 2 | `20250625` (`86098128`) | MIT | `VERIFIED` |
| 3 | `kajisho5/ffmpeg-skill` | 2 | `v4.40.43` (`1613a319`) | MIT | `VERIFIED` |
| 4 | `ychoi-kr/claude-ffmpeg-skill` | 2 | `v0.2` (`b88cb5ce`) | MIT | `VERIFIED` |
| 5 | `remotion-dev/remotion` | 3 | `v4.0.551` (`455b9cc2`) | Remotion License | `VERIFIED` |
| 6 | `heygen-com/hyperframes` | 3 | `v0.10.69` (`cd1bfe68`) | Apache-2.0 | `VERIFIED` |
| 7 | `kurbaitaev/ghost-editor` | 4 | `v0.5.0` (`daff16f6`) | MIT | `VERIFIED` |
| 8 | `AgriciDaniel/claude-shorts` | 4 | `v1.0.0` (`a369fad9`) | MIT | `VERIFIED` |
| 9 | `iart-ai/motion-skills` | 5 | `eaa73411` | MIT | `VERIFIED` |
| 10 | `Barty-Bart/motion-graphics` | 5 | `3d83d987` | MIT + CC0 SFX | `PARTIALLY COMPATIBLE` (`object-separation` SAM 2 deferred) |
| 11 | `mattypark/Motion-graphics-skill` | 5 | `5db58962` | **None** | `BLOCKED` (zero files copied) |
| 12 | `CloudAI-X/threejs-skills` | 6 | `9dd1234d` | MIT | `VERIFIED` |
| 13 | `Impertio-Studio/Three.js-Claude-Skill-Package` | 6 | `v1.1.1` (`6c190f0d`) | MIT | `VERIFIED` |
| 14 | `mrdoob/three.js` | 6 | `r188` (`0.188.0`) | MIT | `VERIFIED` |
| 15 | `pmndrs/react-three-fiber` | 6 | `v9.8.2` | MIT | `VERIFIED` |
| 16 | `pmndrs/drei` | 6 | `v10.7.9` | MIT | `VERIFIED` |
| 17 | `LPengYang/MotionClone` | 7 | `8b3d937f` | **None** | `GPU EXECUTION BLOCKED` (spec only, no source vendored) |
| 18 | `zhuyansen/awesome-claude-video-skills` | 7 | `fb9d085d` | CC0-1.0 (list only) | `REGISTERED` (746-repo catalog) |
| +S | `remotion-dev/skills` (supplemental) | 5 | `2d814248` | Remotion License | `VERIFIED` |

## 2. Phase 8 Spatial Talking Head Libraries

| Library | Version | License | Provider | Status |
| --- | --- | --- | --- | --- |
| `google-ai-edge/mediapipe` | `1.5.0` (`--no-deps`) | Apache-2.0 | XNNPACK CPU | `VERIFIED` |
| `opencv/opencv` (`opencv-python-headless`) | `5.1.0.95` | Apache-2.0 | CPU | `VERIFIED` |
| `danielgatis/rembg` (`rembg[cpu]`) | `2.0.98` | MIT (`u2netp`: Apache-2.0) | CPUExecutionProvider | `VERIFIED` |
| `microsoft/onnxruntime` | `1.32.0` | MIT | CPUExecutionProvider | `VERIFIED` |

## 3. Production Modes (`MODE 01`–`MODE 09`)

- `MODE 01`–`MODE 07`: **`VERIFIED_COMPONENTS`** (all underlying CPU engines smoke-tested; real production footage tuning remains ongoing).
- `MODE 08` (Reference-Based Editing): **`NOT IMPLEMENTED`** (prepared placeholder only).
- `MODE 09` (Generative Video & Motion Transfer / MotionClone): **`GPU EXECUTION BLOCKED`**.

## 4. Known Non-Available Features on CPU Cloud VM

- CUDA/NVIDIA GPU generative inference (MotionClone, AnimateDiff, SD 1.5), SAM 2 / MatAnyone heavy matting, WebGPU / WebXR, paid cloud APIs (`GEMINI_API_KEY`, `ELEVENLABS_API_KEY`, HeyGen — disabled by default).
