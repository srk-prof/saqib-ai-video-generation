---
name: face-body-tracking
description: Local CPU MediaPipe Tasks face detection, 478 face landmarks, 33 body pose landmarks, and 21-point hand landmarks with EMA smoothing, gesture speed, and timestamp-preserving JSON export (engines/spatial_talking_head/tracker.py).
---

# Face & Body Tracking

Executable module: [`engines/spatial_talking_head/tracker.py`](../../../engines/spatial_talking_head/tracker.py) (`PresenterTracker`, `save_tracking_json`).

## Tracked Signals (100% Local)

- `blaze_face_short_range.tflite`: face bbox + confidence.
- `face_landmarker.task`: 478 landmarks + nose-tip `head_center_px`.
- `pose_landmarker_lite.task`: 33 landmarks, smoothed `subject_center_px`, `shoulder_span_px`, `dynamic_scale_proxy`.
- `hand_landmarker.task`: up to 2 hands (21 landmarks each) + `gesture_velocity_px`.

All records preserve `pts_ms` timestamps and include tracking-recovery fallback when a frame drops pose detection.
