---
name: motionclone-generation-director
description: Hardware-gated director for LPengYang/MotionClone reference-based AI motion transfer (camera motion, object motion, local/global motion control, T2V/I2V motion guidance). Performs CUDA/VRAM/Python compatibility checks via engines/motionclone/check_compatibility.py and strictly reports GPU EXECUTION BLOCKED on CPU-only hosts.
---

# MotionClone Generation Director

Manages the isolated, GPU-ready integration specification for [`LPengYang/MotionClone`](https://github.com/LPengYang/MotionClone) pinned at commit `8b3d937f005a90c2950c2ec96332fa5c34190c70`.

## Current Environment Status

**`INTEGRATION PREPARED — GPU EXECUTION BLOCKED`**

Do **not** claim MotionClone inference works on CPU-only hosts. Always run the live hardware compatibility check before attempting any workflow:

```bash
python3 engines/motionclone/check_compatibility.py
```

## Verified Artifacts (No Unlicensed Upstream Source Copied)

- [`engines/motionclone/check_compatibility.py`](../../../engines/motionclone/check_compatibility.py) — Hardware, PyTorch CUDA, Python version, VRAM, and disk checker + manifest validator.
- [`engines/motionclone/config.template.json`](../../../engines/motionclone/config.template.json) — Pinned commit, capability catalog, hardware thresholds, and model weight manifest.
- [`engines/motionclone/environment-gpu.yaml`](../../../engines/motionclone/environment-gpu.yaml) — Isolated Conda specification (`python=3.11.3`, `pytorch=2.0.1`, `pytorch-cuda=11.8`, `diffusers==0.16.0`, `transformers==4.28.1`, `xformers==0.0.20`).
- [`engines/motionclone/MODEL_SETUP.md`](../../../engines/motionclone/MODEL_SETUP.md) — Step-by-step isolated GPU deployment and model download instructions (SD v1.5, RealisticVision V5.1, AnimateDiff v3, SparseCtrl).

## Supported Capabilities (When Deployed on NVIDIA GPU)

- Reference-based motion generation
- Camera motion transfer
- Object motion transfer
- Local motion control & global motion control
- Text-to-video (T2V) and image-to-video (I2V) motion guidance

## Mandatory Guardrails

1. **Never** run MotionClone inference on CPU-only machines or downgrade the workspace Python `3.12` / PyTorch `2.16.0+cpu` environment.
2. **Never** present Remotion, HyperFrames, or Three.js keyframe animation as "MotionClone inference."
3. **Never** copy upstream Python source files into this repository until an explicit open-source license is published by the upstream authors (`LPengYang/MotionClone` currently has no `LICENSE` file).
4. **Never** download ~10–12+ GB model weights in CPU-only cloud VMs.
5. When `check_compatibility.py` reports `GPU EXECUTION BLOCKED`, route deterministic animation tasks via [`advanced-motion-router`](../advanced-motion-router/SKILL.md) to Three.js, Remotion, or HyperFrames and clearly inform the user that generative motion transfer requires a CUDA GPU host.
