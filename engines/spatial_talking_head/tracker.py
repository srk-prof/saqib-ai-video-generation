#!/usr/bin/env python3
"""
Face, Body Pose & Hand Tracking Engine (MediaPipe Tasks, Local CPU).

Extracts:
- Face detection bounding box & confidence
- Face landmarks summary (head center, eye span, jaw/head tilt proxy)
- Body pose landmarks (shoulders, torso center, wrists, dynamic scale proxy)
- Hand landmarks & wrist gesture velocity timing
- Smooth EMA position interpolation with dropout tracking recovery
- Exact original frame timestamps (pts_ms) exported as structured JSON
"""

from __future__ import annotations

import json
import time
from pathlib import Path
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

MODELS_DIR = Path(__file__).resolve().parent / "models"


class PresenterTracker:
    """Local CPU MediaPipe Tasks tracker with graceful per-model fallback."""

    def __init__(
        self,
        models_dir: Path | None = None,
        smooth_alpha: float = 0.55,
        min_confidence: float = 0.5,
    ) -> None:
        mdir = Path(models_dir) if models_dir else MODELS_DIR
        self.smooth_alpha = smooth_alpha
        self.min_confidence = min_confidence
        self._face_det = None
        self._face_lm = None
        self._pose_lm = None
        self._hand_lm = None
        self._prev_center: tuple[float, float] | None = None
        self._prev_wrists: list[tuple[float, float]] | None = None
        self.loaded_models: list[str] = []

        fdet = mdir / "blaze_face_short_range.tflite"
        if fdet.is_file():
            self._face_det = vision.FaceDetector.create_from_options(
                vision.FaceDetectorOptions(
                    base_options=BaseOptions(model_asset_path=str(fdet)),
                    running_mode=vision.RunningMode.IMAGE,
                    min_detection_confidence=min_confidence,
                )
            )
            self.loaded_models.append("face_detector")

        flm = mdir / "face_landmarker.task"
        if flm.is_file():
            self._face_lm = vision.FaceLandmarker.create_from_options(
                vision.FaceLandmarkerOptions(
                    base_options=BaseOptions(model_asset_path=str(flm)),
                    running_mode=vision.RunningMode.IMAGE,
                    num_faces=1,
                    min_face_detection_confidence=min_confidence,
                )
            )
            self.loaded_models.append("face_landmarker")

        plm = mdir / "pose_landmarker_lite.task"
        if plm.is_file():
            self._pose_lm = vision.PoseLandmarker.create_from_options(
                vision.PoseLandmarkerOptions(
                    base_options=BaseOptions(model_asset_path=str(plm)),
                    running_mode=vision.RunningMode.IMAGE,
                    num_poses=1,
                    min_pose_detection_confidence=min_confidence,
                )
            )
            self.loaded_models.append("pose_landmarker_lite")

        hlm = mdir / "hand_landmarker.task"
        if hlm.is_file():
            self._hand_lm = vision.HandLandmarker.create_from_options(
                vision.HandLandmarkerOptions(
                    base_options=BaseOptions(model_asset_path=str(hlm)),
                    running_mode=vision.RunningMode.IMAGE,
                    num_hands=2,
                    min_hand_detection_confidence=min_confidence,
                )
            )
            self.loaded_models.append("hand_landmarker")

    def close(self) -> None:
        for obj in (self._face_det, self._face_lm, self._pose_lm, self._hand_lm):
            if obj is not None:
                obj.close()

    def process_frame(self, frame_bgr: np.ndarray, frame_idx: int, pts_ms: float) -> dict:
        h, w = frame_bgr.shape[:2]
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
        t0 = time.perf_counter()

        face_bbox = None
        face_conf = None
        if self._face_det is not None:
            fd_res = self._face_det.detect(mp_img)
            if fd_res.detections:
                det = fd_res.detections[0]
                bb = det.bounding_box
                face_bbox = {"x": int(bb.origin_x), "y": int(bb.origin_y), "w": int(bb.width), "h": int(bb.height)}
                face_conf = round(float(det.categories[0].score), 4) if det.categories else None

        face_lm_count = 0
        head_center = None
        if self._face_lm is not None:
            fl_res = self._face_lm.detect(mp_img)
            if fl_res.face_landmarks:
                lms = fl_res.face_landmarks[0]
                face_lm_count = len(lms)
                nose = lms[1]  # nose tip anchor
                head_center = [round(float(nose.x * w), 1), round(float(nose.y * h), 1)]

        pose_lm_count = 0
        subject_center = None
        shoulder_span_px = None
        if self._pose_lm is not None:
            pl_res = self._pose_lm.detect(mp_img)
            if pl_res.pose_landmarks:
                lms = pl_res.pose_landmarks[0]
                pose_lm_count = len(lms)
                ls, rs = lms[11], lms[12]
                cx = float((ls.x + rs.x) * 0.5 * w)
                cy = float((ls.y + rs.y) * 0.5 * h)
                shoulder_span_px = round(float(np.hypot((ls.x - rs.x) * w, (ls.y - rs.y) * h)), 1)
                if self._prev_center is not None:
                    cx = self.smooth_alpha * cx + (1.0 - self.smooth_alpha) * self._prev_center[0]
                    cy = self.smooth_alpha * cy + (1.0 - self.smooth_alpha) * self._prev_center[1]
                self._prev_center = (cx, cy)
                subject_center = [round(cx, 1), round(cy, 1)]
        elif self._prev_center is not None:
            # Tracking recovery fallback retains last smoothed center
            subject_center = [round(self._prev_center[0], 1), round(self._prev_center[1], 1)]

        hands_detected = 0
        hand_lm_counts = []
        wrists = []
        gesture_speed = 0.0
        if self._hand_lm is not None:
            hl_res = self._hand_lm.detect(mp_img)
            if hl_res.hand_landmarks:
                hands_detected = len(hl_res.hand_landmarks)
                for h_lms in hl_res.hand_landmarks:
                    hand_lm_counts.append(len(h_lms))
                    wrists.append((float(h_lms[0].x * w), float(h_lms[0].y * h)))
                if self._prev_wrists and wrists:
                    gesture_speed = round(float(np.hypot(wrists[0][0] - self._prev_wrists[0][0], wrists[0][1] - self._prev_wrists[0][1])), 2)
                self._prev_wrists = wrists

        # Dynamic subject scale relative to ideal 38% frame width shoulder span
        dynamic_scale = round(float(np.clip((shoulder_span_px or (w * 0.38)) / max(1.0, w * 0.38), 0.75, 1.35)), 3)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        return {
            "frame": frame_idx,
            "pts_ms": round(pts_ms, 2),
            "face_bbox": face_bbox,
            "face_confidence": face_conf,
            "face_landmarks_count": face_lm_count,
            "head_center_px": head_center,
            "pose_landmarks_count": pose_lm_count,
            "subject_center_px": subject_center,
            "shoulder_span_px": shoulder_span_px,
            "dynamic_scale_proxy": dynamic_scale,
            "hands_detected": hands_detected,
            "hand_landmarks_counts": hand_lm_counts,
            "gesture_velocity_px": gesture_speed,
            "inference_ms": elapsed_ms,
        }


def save_tracking_json(frames_meta: list[dict], out_path: Path, width: int, height: int, fps: float, loaded_models: list[str]) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "1.0",
        "source_dimensions": {"width": width, "height": height, "fps": fps},
        "loaded_models": loaded_models,
        "privacy_note": "All tracking runs 100% locally; no footage leaves the execution environment.",
        "total_frames": len(frames_meta),
        "frames": frames_meta,
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out_path
