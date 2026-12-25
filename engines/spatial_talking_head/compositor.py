#!/usr/bin/env python3
"""
9-Layer Spatial Talking Head Compositor (CPU-compatible).

Layer Stack:
  L01 — Studio background
  L02 — Environmental shadows & radial depth
  L03 — Background motion graphics (RGBA / behind presenter)
  L04 — Background 3D objects (RGBA / behind presenter)
  L05 — Isolated presenter footage (RGBA cutout + contact shadow + dynamic scale/pos)
  L06 — Foreground 3D objects (RGBA / in front of presenter)
  L07 — Foreground motion graphics (RGBA / in front of presenter)
  L08 — Kinetic typography & captions (RGBA / safe-zone aware)
  L09 — Final visual effects & subtle grade overlays

Supports:
- Alpha-capable intermediate export (VP9 yuva420p WebM or RGBA PNG sequence)
- Flattened final H.264 MP4 export (libx264, yuv420p, +faststart, AAC 48kHz stereo)
- Left / center / right presenter placement & safe-zone checking
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess
import cv2
import numpy as np


@dataclass
class LayerSpec:
    width: int = 540
    height: int = 960
    fps: int = 30
    presenter_layout: str = "center"   # left | center | right
    presenter_scale: float = 1.0
    contact_shadow: bool = True


def safe_zone_rect(width: int, height: int) -> dict:
    """Standard 9:16 Reels/Shorts UI-safe margins."""
    return {
        "x_min": int(width * 0.06),
        "x_max": int(width * 0.86),   # avoid right action icons
        "y_min": int(height * 0.08),  # avoid top bar
        "y_max": int(height * 0.82),  # avoid bottom caption/CTA UI
    }


def make_studio_background(width: int, height: int, primary_bgr=(34, 18, 12), accent_bgr=(120, 62, 22)) -> np.ndarray:
    """L01 + L02: Parameterized dark studio gradient with radial depth glow."""
    y, x = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (x - width * 0.5) / (width * 0.6)
    ny = (y - height * 0.42) / (height * 0.55)
    rad = np.clip(1.0 - np.sqrt(nx * nx + ny * ny), 0.0, 1.0) ** 1.7
    base = np.zeros((height, width, 3), dtype=np.float32)
    for c in range(3):
        base[..., c] = primary_bgr[c] * (1.0 - rad * 0.65) + accent_bgr[c] * rad * 0.85
    # L02 subtle vertical vignette floor shadow
    vign = np.clip(1.0 - 0.35 * ((y / max(1, height - 1)) ** 2.2), 0.5, 1.0)[..., None]
    return np.clip(base * vign, 0, 255).astype(np.uint8)


def alpha_composite_rgba(dst_bgr: np.ndarray, src_rgba: np.ndarray, offset_x: int = 0, offset_y: int = 0) -> np.ndarray:
    """Composite BGRA/RGBA (H,W,4) uint8 onto BGR (H,W,3) uint8 using straight alpha."""
    out = dst_bgr.astype(np.float32)
    h_dst, w_dst = out.shape[:2]
    h_src, w_src = src_rgba.shape[:2]
    x0, y0 = max(0, offset_x), max(0, offset_y)
    x1, y1 = min(w_dst, offset_x + w_src), min(h_dst, offset_y + h_src)
    if x1 <= x0 or y1 <= y0:
        return dst_bgr
    sx0, sy0 = x0 - offset_x, y0 - offset_y
    sx1, sy1 = sx0 + (x1 - x0), sy0 + (y1 - y0)
    patch = src_rgba[sy0:sy1, sx0:sx1].astype(np.float32)
    # src_rgba here expects BGRA for OpenCV consistency
    alpha = (patch[..., 3:4] / 255.0)
    out[y0:y1, x0:x1] = patch[..., :3] * alpha + out[y0:y1, x0:x1] * (1.0 - alpha)
    return np.clip(out, 0, 255).astype(np.uint8)


def place_presenter_layer(
    width: int,
    height: int,
    presenter_bgra: np.ndarray,
    layout: str = "center",
    scale: float = 1.0,
) -> tuple[np.ndarray, int, int]:
    """Scale and position presenter cutout for left/center/right composition."""
    ph, pw = presenter_bgra.shape[:2]
    target_h = max(16, int(height * 0.94 * scale))
    aspect = pw / max(1, ph)
    target_w = max(16, int(target_h * aspect))
    resized = cv2.resize(presenter_bgra, (target_w, target_h), interpolation=cv2.INTER_AREA if target_h < ph else cv2.INTER_LINEAR)
    if layout == "left":
        ox = int(width * 0.0) - int(target_w * 0.12)
    elif layout == "right":
        ox = width - target_w + int(target_w * 0.12)
    else:
        ox = (width - target_w) // 2
    oy = height - target_h
    return resized, ox, oy


def render_9layer_frame(
    layers: dict[str, np.ndarray | None],
    spec: LayerSpec,
) -> np.ndarray:
    """
    Composite all 9 layers in exact Z-order.
    All optional overlay arrays are uint8 BGRA matching (spec.height, spec.width, 4),
    except L01_studio_bg which may be BGR (H,W,3).
    """
    w, h = spec.width, spec.height
    canvas = layers.get("L01_studio_bg")
    if canvas is None:
        canvas = make_studio_background(w, h)
    else:
        canvas = cv2.resize(canvas[..., :3], (w, h)).copy()

    # L02..L04: Behind presenter
    for key in ("L02_shadows_depth", "L03_bg_motion_graphics", "L04_bg_3d_objects"):
        arr = layers.get(key)
        if arr is not None:
            canvas = alpha_composite_rgba(canvas, arr)

    # L05: Presenter cutout + optional soft drop/contact shadow
    pres = layers.get("L05_presenter_bgra")
    if pres is not None:
        placed, ox, oy = place_presenter_layer(w, h, pres, layout=spec.presenter_layout, scale=spec.presenter_scale)
        if spec.contact_shadow:
            shadow_alpha = cv2.GaussianBlur(placed[..., 3], (25, 25), 0).astype(np.float32) * 0.45
            shadow = np.zeros_like(placed)
            shadow[..., 3] = np.clip(shadow_alpha, 0, 255).astype(np.uint8)
            canvas = alpha_composite_rgba(canvas, shadow, ox + 10, oy + 14)
        canvas = alpha_composite_rgba(canvas, placed, ox, oy)

    # L06..L09: In front of presenter
    for key in ("L06_fg_3d_objects", "L07_fg_motion_graphics", "L08_kinetic_captions", "L09_vfx_overlays"):
        arr = layers.get(key)
        if arr is not None:
            canvas = alpha_composite_rgba(canvas, arr)
    return canvas


def encode_alpha_webm(png_pattern: str, out_webm: Path, fps: int = 30) -> Path:
    """Export RGBA PNG sequence to alpha-capable VP9 yuva420p WebM intermediate."""
    out_webm.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(fps), "-i", png_pattern,
        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "32",
        "-auto-alt-ref", "0", str(out_webm),
    ]
    subprocess.run(cmd, check=True)
    return out_webm


def encode_final_mp4(
    frames_pattern: str,
    out_mp4: Path,
    fps: int = 30,
    audio_path: Path | None = None,
    crf: int = 20,
    preset: str = "fast",
) -> Path:
    """Encode final flattened H.264 MP4 (yuv420p, +faststart, optional AAC 48kHz stereo)."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(fps), "-i", frames_pattern,
    ]
    if audio_path and audio_path.is_file():
        cmd += ["-i", str(audio_path), "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k", "-shortest"]
    cmd += [
        "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-r", str(fps), "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    return out_mp4
