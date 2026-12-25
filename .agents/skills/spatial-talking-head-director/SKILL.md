---
name: spatial-talking-head-director
description: Master orchestrator for the CPU-compatible 9-layer Spatial Talking Head Editing Engine (Phase 8). Coordinates MediaPipe/Rembg segmentation, temporal stabilization, face/pose/hand tracking, speech-to-graphics timelines, Remotion/Three.js compositing, sound design, and automated QC.
---

# Spatial Talking Head Director

End-to-end orchestrator for **SAQIB AI VIDEO GENERATION 1.0** Phase 8 (`engines/spatial_talking_head/`).

## Executable Pipeline

1. **Models:** `python3 engines/spatial_talking_head/download_models.py` (5 lightweight MediaPipe Tasks models, ~17 MB total, SHA-256 verified via `model_manifest.json`).
2. **Segmentation (`L05`):** [`segmenter.py`](../../../engines/spatial_talking_head/segmenter.py) (`PresenterSegmenter` — MediaPipe `selfie_segmenter.tflite` or Rembg `u2netp` on `CPUExecutionProvider`).
3. **Stabilization:** [`temporal_stabilizer.py`](../../../engines/spatial_talking_head/temporal_stabilizer.py) (`TemporalMaskStabilizer` — EMA, optical-flow alignment, scene-cut reset, hole filling).
4. **Tracking:** [`tracker.py`](../../../engines/spatial_talking_head/tracker.py) (`PresenterTracker` — face bbox, 478 face landmarks, 33 pose landmarks, 21/hand landmarks, JSON export).
5. **Speech-to-Graphics:** [`speech_to_graphics.py`](../../../engines/spatial_talking_head/speech_to_graphics.py) (Whisper Hindi/English/Hinglish JSON → 9-layer visual timeline JSON).
6. **Compositing:** [`compositor.py`](../../../engines/spatial_talking_head/compositor.py) + Remotion [`Phase8SpatialTalkingHead.tsx`](../../../engines/remotion/src/compositions/Phase8SpatialTalkingHead.tsx).
7. **Sound:** [`sound_design.py`](../../../engines/spatial_talking_head/sound_design.py) (loudness, denoise, ducking, procedural SFX, clipping checks).
8. **QC:** [`qc_validator.py`](../../../engines/spatial_talking_head/qc_validator.py) (mask flicker, tracking jitter, safe-zone, occlusion, FFprobe & A/V sync).

## Hardware & Quality Rules

- CPU-only VM: keep Remotion/Three.js on `--gl=swangle --concurrency=1`; preview at `540×960` before full `1080×1920`.
- All personal footage stays 100% local; zero paid APIs.
- Always distinguish automated metrics from subjective human visual review.
