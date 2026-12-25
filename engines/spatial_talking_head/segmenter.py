#!/usr/bin/env python3
"""
AI Presenter Segmentation Engine (CPU-compatible: MediaPipe Tasks & Rembg ONNX).

Features:
- MediaPipe ImageSegmenter (selfie_segmenter.tflite — ~0.24 MB, Apache-2.0)
- Rembg alternative engine (u2netp default ~4.7 MB; CPUExecutionProvider only)
- Cached model sessions reused across frames
- Confidence threshold, mask refinement, feathering, hair-edge soft blend
- Background replacement & transparent BGRA/RGBA cutout export
- Timing & peak RSS memory reporting
"""

from __future__ import annotations

import resource
import time
from pathlib import Path
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

from .temporal_stabilizer import refine_mask

HERE = Path(__file__).resolve().parent
DEFAULT_MP_SEG_MODEL = HERE / "models" / "selfie_segmenter.tflite"


def peak_rss_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 2)


class PresenterSegmenter:
    """Reusable cached session wrapper for MediaPipe and Rembg CPU segmentation."""

    def __init__(
        self,
        engine: str = "mediapipe",
        model_path: Path | None = None,
        rembg_model: str = "u2netp",
        confidence_threshold: float = 0.5,
        feather_px: int = 3,
        max_side: int = 540,
    ) -> None:
        self.engine = engine.lower()
        self.confidence_threshold = confidence_threshold
        self.feather_px = feather_px
        self.max_side = max_side
        self.rembg_model = rembg_model
        self._mp_segmenter = None
        self._rembg_session = None
        self.times_ms: list[float] = []

        if self.engine == "mediapipe":
            mp_path = Path(model_path) if model_path else DEFAULT_MP_SEG_MODEL
            if not mp_path.is_file():
                raise FileNotFoundError(f"MediaPipe model missing: {mp_path}. Run download_models.py.")
            opts = vision.ImageSegmenterOptions(
                base_options=BaseOptions(model_asset_path=str(mp_path)),
                running_mode=vision.RunningMode.IMAGE,
                output_confidence_masks=True,
                output_category_mask=False,
            )
            self._mp_segmenter = vision.ImageSegmenter.create_from_options(opts)
        elif self.engine == "rembg":
            import rembg
            self._rembg_session = rembg.new_session(
                rembg_model,
                providers=["CPUExecutionProvider"],
            )
        else:
            raise ValueError(f"Unsupported segmentation engine: {engine}")

    def close(self) -> None:
        if self._mp_segmenter is not None:
            self._mp_segmenter.close()
            self._mp_segmenter = None

    def _downscale_for_inference(self, frame_bgr: np.ndarray) -> np.ndarray:
        h, w = frame_bgr.shape[:2]
        m = max(h, w)
        if self.max_side and m > self.max_side:
            s = self.max_side / float(m)
            return cv2.resize(frame_bgr, (max(16, int(w * s)), max(16, int(h * s))), interpolation=cv2.INTER_AREA)
        return frame_bgr

    def predict_raw_mask(self, frame_bgr: np.ndarray) -> np.ndarray:
        """Return float32 [0, 1] foreground mask resized to original frame_bgr HxW."""
        h, w = frame_bgr.shape[:2]
        small = self._downscale_for_inference(frame_bgr)
        t0 = time.perf_counter()

        if self.engine == "mediapipe":
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
            res = self._mp_segmenter.segment(mp_img)
            if not res.confidence_masks:
                mask_small = np.zeros(small.shape[:2], dtype=np.float32)
            else:
                # selfie_segmenter returns 1 foreground mask (person) OR 2 masks (bg, person)
                raw = res.confidence_masks[-1].numpy_view()
                mask_small = np.squeeze(raw).astype(np.float32)
        else:
            from PIL import Image
            import rembg
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            pil_in = Image.fromarray(rgb)
            alpha_img = rembg.remove(pil_in, session=self._rembg_session, only_mask=True)
            mask_small = np.asarray(alpha_img, dtype=np.float32) / 255.0

        self.times_ms.append((time.perf_counter() - t0) * 1000.0)
        mask_small = np.clip(mask_small, 0.0, 1.0)
        if mask_small.shape[:2] != (h, w):
            return cv2.resize(mask_small, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        return mask_small

    def extract_foreground_bgra(self, frame_bgr: np.ndarray, mask_f32: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
        """Return (BGRA uint8 cutout, refined float32 mask)."""
        if mask_f32 is None:
            raw = self.predict_raw_mask(frame_bgr)
            mask = refine_mask(
                raw,
                morph_open_px=3,
                morph_close_px=5,
                feather_px=self.feather_px,
                fill_holes=True,
                confidence_threshold=self.confidence_threshold,
            )
        else:
            mask = np.clip(mask_f32.astype(np.float32), 0.0, 1.0)
        alpha_u8 = np.clip(mask * 255.0, 0, 255).astype(np.uint8)
        bgra = np.dstack([frame_bgr, alpha_u8])
        return bgra, mask

    def replace_background(self, frame_bgr: np.ndarray, bg_bgr: np.ndarray, mask_f32: np.ndarray) -> np.ndarray:
        bg_resized = cv2.resize(bg_bgr, (frame_bgr.shape[1], frame_bgr.shape[0]))
        a = np.clip(mask_f32, 0.0, 1.0)[..., None]
        out = frame_bgr.astype(np.float32) * a + bg_resized.astype(np.float32) * (1.0 - a)
        return np.clip(out, 0, 255).astype(np.uint8)

    def perf_stats(self) -> dict:
        if not self.times_ms:
            return {"frames": 0, "mean_ms": 0.0, "fps_estimate": 0.0, "peak_rss_mb": peak_rss_mb()}
        mean_ms = float(np.mean(self.times_ms))
        return {
            "engine": self.engine,
            "frames": len(self.times_ms),
            "mean_ms": round(mean_ms, 2),
            "fps_estimate": round(1000.0 / max(mean_ms, 1e-3), 2),
            "peak_rss_mb": peak_rss_mb(),
        }
