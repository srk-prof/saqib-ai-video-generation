#!/usr/bin/env python3
"""
Temporal Mask Consistency & OpenCV Refinement Module.

Provides video-specific presenter alpha-mask stabilization:
- Scene-cut-aware temporal buffer reset (histogram / MAD spike)
- Optional Farneback optical-flow-assisted mask warping
- Exponential moving average (EMA) smoothing with ghosting guard
- Morphological open/close cleanup, hole filling, and feathering
- Quantitative flicker metric (frame-to-frame alpha MAD)
"""

from __future__ import annotations

from dataclasses import dataclass
import cv2
import numpy as np


@dataclass
class StabilizerConfig:
    ema_alpha: float = 0.65            # Weight on CURRENT mask (higher = less lag/ghosting)
    use_optical_flow: bool = True      # Warp previous mask with Farneback flow before blend
    flow_scale: float = 0.5            # Downscale factor for CPU optical flow speed
    scene_cut_mad_threshold: float = 35.0
    morph_open_px: int = 3
    morph_close_px: int = 5
    feather_px: int = 3
    fill_holes: bool = True
    hole_min_area_ratio: float = 0.0005
    motion_ghost_guard: float = 0.35   # If mask delta exceeds threshold, boost current weight


def fill_mask_holes(binary_mask_u8: np.ndarray) -> np.ndarray:
    """Fill interior holes inside foreground mask using flood-fill from border."""
    h, w = binary_mask_u8.shape[:2]
    inv = cv2.bitwise_not(binary_mask_u8)
    flood = inv.copy()
    ff_mask = np.zeros((h + 2, w + 2), np.uint8)
    # Seed all four corners so exterior background is cleared
    for sx, sy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if flood[sy, sx] == 255:
            cv2.floodFill(flood, ff_mask, (sx, sy), 0)
    holes = flood
    return cv2.bitwise_or(binary_mask_u8, holes)


def refine_mask(
    mask_f32: np.ndarray,
    morph_open_px: int = 3,
    morph_close_px: int = 5,
    feather_px: int = 3,
    fill_holes: bool = True,
    confidence_threshold: float = 0.5,
) -> np.ndarray:
    """Clean, fill holes, and feather a float32 [0, 1] segmentation alpha mask."""
    m = np.clip(mask_f32.astype(np.float32), 0.0, 1.0)
    u8 = (m >= confidence_threshold).astype(np.uint8) * 255

    if morph_open_px > 1:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (morph_open_px, morph_open_px))
        u8 = cv2.morphologyEx(u8, cv2.MORPH_OPEN, k)
    if morph_close_px > 1:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (morph_close_px, morph_close_px))
        u8 = cv2.morphologyEx(u8, cv2.MORPH_CLOSE, k)
    if fill_holes:
        u8 = fill_mask_holes(u8)

    # Blend soft raw mask inside boundary band to preserve hair/edge gradients
    hard_f = u8.astype(np.float32) / 255.0
    if feather_px > 0:
        ksize = feather_px * 2 + 1
        soft_edge = cv2.GaussianBlur(hard_f, (ksize, ksize), 0)
        # Preserve interior confidence while keeping crisp outer cleanup
        edge_band = ((soft_edge > 0.05) & (soft_edge < 0.95)).astype(np.float32)
        out = hard_f * (1.0 - edge_band) + (0.55 * soft_edge + 0.45 * m) * edge_band
    else:
        out = hard_f
    return np.clip(out, 0.0, 1.0).astype(np.float32)


class TemporalMaskStabilizer:
    """Stateful video mask stabilizer with scene-cut resets and optional optical flow."""

    def __init__(self, config: StabilizerConfig | None = None) -> None:
        self.cfg = config or StabilizerConfig()
        self.prev_gray: np.ndarray | None = None
        self.prev_mask: np.ndarray | None = None
        self.scene_cuts: list[int] = []
        self.frame_idx: int = 0
        self.raw_flicker: list[float] = []
        self.stab_flicker: list[float] = []
        self._last_raw_mask: np.ndarray | None = None

    def reset(self) -> None:
        self.prev_gray = None
        self.prev_mask = None

    def _warp_prev_mask(self, prev_gray: np.ndarray, curr_gray: np.ndarray, prev_mask: np.ndarray) -> np.ndarray:
        s = self.cfg.flow_scale
        h, w = curr_gray.shape[:2]
        if s < 1.0:
            pg = cv2.resize(prev_gray, (max(16, int(w * s)), max(16, int(h * s))), interpolation=cv2.INTER_AREA)
            cg = cv2.resize(curr_gray, (max(16, int(w * s)), max(16, int(h * s))), interpolation=cv2.INTER_AREA)
        else:
            pg, cg = prev_gray, curr_gray
        flow = cv2.calcOpticalFlowFarneback(pg, cg, None, 0.5, 3, 15, 2, 5, 1.2, 0)
        if s < 1.0:
            flow = cv2.resize(flow, (w, h), interpolation=cv2.INTER_LINEAR)
            flow *= (1.0 / s)
        grid_x, grid_y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        map_x = grid_x - flow[..., 0]
        map_y = grid_y - flow[..., 1]
        return cv2.remap(prev_mask, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)

    def step(self, frame_bgr: np.ndarray, raw_mask_f32: np.ndarray) -> tuple[np.ndarray, dict]:
        curr_gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
        refined = refine_mask(
            raw_mask_f32,
            morph_open_px=self.cfg.morph_open_px,
            morph_close_px=self.cfg.morph_close_px,
            feather_px=self.cfg.feather_px,
            fill_holes=self.cfg.fill_holes,
        )

        scene_cut = False
        flow_used = False
        if self.prev_gray is not None and self.prev_mask is not None and self.prev_gray.shape == curr_gray.shape:
            frame_mad = float(np.mean(np.abs(curr_gray.astype(np.float32) - self.prev_gray.astype(np.float32))))
            if frame_mad >= self.cfg.scene_cut_mad_threshold:
                scene_cut = True
                self.scene_cuts.append(self.frame_idx)
                self.reset()
                stabilized = refined
            else:
                prev_aligned = self.prev_mask
                if self.cfg.use_optical_flow:
                    prev_aligned = self._warp_prev_mask(self.prev_gray, curr_gray, self.prev_mask)
                    flow_used = True
                mask_delta = float(np.mean(np.abs(refined - prev_aligned)))
                # Anti-ghosting guard: trust current mask more during large rapid movement
                alpha = self.cfg.ema_alpha
                if mask_delta > self.cfg.motion_ghost_guard:
                    alpha = min(0.92, alpha + 0.25)
                stabilized = alpha * refined + (1.0 - alpha) * prev_aligned
                stabilized = np.clip(stabilized, 0.0, 1.0).astype(np.float32)
        else:
            stabilized = refined

        if self._last_raw_mask is not None and self._last_raw_mask.shape == raw_mask_f32.shape:
            self.raw_flicker.append(float(np.mean(np.abs(raw_mask_f32 - self._last_raw_mask))))
        if self.prev_mask is not None and not scene_cut and self.prev_mask.shape == stabilized.shape:
            self.stab_flicker.append(float(np.mean(np.abs(stabilized - self.prev_mask))))

        self.prev_gray = curr_gray
        self.prev_mask = stabilized.copy()
        self._last_raw_mask = raw_mask_f32.astype(np.float32).copy()
        meta = {
            "frame": self.frame_idx,
            "scene_cut_reset": scene_cut,
            "optical_flow_used": flow_used,
            "coverage": round(float(np.mean(stabilized >= 0.5)), 4),
        }
        self.frame_idx += 1
        return stabilized, meta

    def summary(self) -> dict:
        raw_mean = round(float(np.mean(self.raw_flicker)), 5) if self.raw_flicker else 0.0
        stab_mean = round(float(np.mean(self.stab_flicker)), 5) if self.stab_flicker else 0.0
        reduction_pct = round(((raw_mean - stab_mean) / raw_mean) * 100.0, 2) if raw_mean > 1e-6 else 0.0
        return {
            "frames_processed": self.frame_idx,
            "scene_cuts_detected": len(self.scene_cuts),
            "scene_cut_frames": self.scene_cuts,
            "raw_mean_mask_mad": raw_mean,
            "stabilized_mean_mask_mad": stab_mean,
            "flicker_reduction_pct": reduction_pct,
        }
