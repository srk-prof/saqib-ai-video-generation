---
name: presenter-segmentation
description: CPU-compatible human background removal and alpha cutout extraction using MediaPipe ImageSegmenter (selfie_segmenter.tflite) and Rembg u2netp (ONNX Runtime CPUExecutionProvider) via engines/spatial_talking_head/segmenter.py.
---

# Presenter Segmentation

Executable module: [`engines/spatial_talking_head/segmenter.py`](../../../engines/spatial_talking_head/segmenter.py) (`PresenterSegmenter`).
Model manifest: [`engines/spatial_talking_head/model_manifest.json`](../../../engines/spatial_talking_head/model_manifest.json).

## Backends

- **MediaPipe Tasks (`mediapipe==1.5.0`, Apache-2.0):** `selfie_segmenter.tflite` (~0.24 MB, default fast CPU backend).
- **Rembg (`rembg[cpu]==2.0.98`, MIT + Apache-2.0 `u2netp`):** `CPUExecutionProvider` via `onnxruntime==1.32.0` (cached session reused across frames).

## Capabilities

- Automatic background removal, foreground BGRA cutout extraction, background replacement, confidence threshold tuning, edge feathering, inference timing & peak RSS tracking.

## Honest Limitations

- Lightweight CPU models are NOT Hollywood-grade hair rotoscoping. Fast motion blur, dark hair on dark backgrounds, or complex hand occlusion must be visually inspected.
