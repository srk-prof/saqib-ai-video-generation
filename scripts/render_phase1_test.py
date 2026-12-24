#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Phase 1 Verification Video Renderer

Renders a genuine 10-second 1080x1920 (9:16) 30 FPS dark premium motion-graphics
video with kinetic typography, smooth transitions, animated vector geometry,
particle field, beat-synced audio-reactive waveform, and synthesized stereo
background audio. Zero paid APIs, 100% deterministic and local.

Output: exports/saqib_phase1_verification_1080x1920_30fps.mp4
"""

from __future__ import annotations

import math
import os
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, sosfilt

REPO_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = REPO_ROOT / "exports" / "saqib_phase1_verification_1080x1920_30fps.mp4"

WIDTH = 1080
HEIGHT = 1920
FPS = 30
DURATION = 10.0
TOTAL_FRAMES = int(FPS * DURATION)  # 300 frames
SAMPLE_RATE = 48000

# Color palette — Dark Premium
BG_TOP = np.array([5, 7, 14], dtype=np.float32)
BG_BOT = np.array([11, 16, 32], dtype=np.float32)
CYAN = (56, 189, 248)       # #38BDF8
INDIGO = (99, 102, 241)     # #6366F1
VIOLET = (168, 85, 247)     # #A855F7
WHITE = (248, 250, 252)     # #F8FAFC
SLATE = (148, 163, 184)     # #94A3B8
DIM_SLATE = (71, 85, 105)   # #475569
EMERALD = (52, 211, 153)    # #34D399


def find_font(family: str, style: str = "Regular") -> str:
    """Resolve a system font path using fc-match with safe fallbacks."""
    queries = [
        f"{family}:style={style}",
        f"{family}",
        f"Inter:style={style}",
        f"Roboto:style={style}",
        f"DejaVu Sans:style={style}",
        "DejaVu Sans",
    ]
    for q in queries:
        try:
            res = subprocess.run(
                ["fc-match", "-f", "%{file}", q],
                capture_output=True,
                text=True,
                check=True,
            )
            path = res.stdout.strip()
            if path and Path(path).is_file():
                return path
        except Exception:
            continue
    raise RuntimeError("No usable TrueType/OpenType font found on system.")


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def seg(t: float, start: float, end: float) -> float:
    if end <= start:
        return 1.0 if t >= end else 0.0
    return clamp((t - start) / (end - start))


def ease_out_cubic(x: float) -> float:
    x = clamp(x)
    return 1.0 - (1.0 - x) ** 3


def ease_out_expo(x: float) -> float:
    x = clamp(x)
    return 1.0 if x == 1.0 else 1.0 - 2.0 ** (-10.0 * x)


def ease_in_out_cubic(x: float) -> float:
    x = clamp(x)
    if x < 0.5:
        return 4.0 * x * x * x
    return 1.0 - ((-2.0 * x + 2.0) ** 3) / 2.0


def ease_out_back(x: float) -> float:
    x = clamp(x)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + c1 * ((x - 1.0) ** 2)


def smooth_pulse(t: float, period: float = 0.5) -> float:
    """120 BPM smooth kick-like pulse envelope for motion sync."""
    phase = (t % period) / period
    return math.exp(-phase * 5.2)


def synthesize_audio(wav_path: Path) -> np.ndarray:
    """
    Synthesize a 10s dark cinematic electronic bed in stereo at 48 kHz:
    - Warm evolving minor-9th synth pad (filtered)
    - Subtle 120 BPM sub pulse
    - Shimmer intro bell and outro resolve
    - Transition whooshes aligned to scene changes (2.4s, 5.4s, 7.6s)
    Returns per-frame RMS energy array (length TOTAL_FRAMES) for visual reactivity.
    """
    rng = np.random.default_rng(42)
    n = int(SAMPLE_RATE * DURATION)
    t = np.linspace(0.0, DURATION, n, endpoint=False, dtype=np.float64)

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    # Chord progression across 10 seconds (frequencies in Hz)
    # 0.0-2.5: Am9, 2.5-5.0: Fmaj7, 5.0-7.5: Cmaj9, 7.5-10.0: Em9 -> resolve
    chords = [
        (0.0, 2.7, [110.00, 164.81, 196.00, 246.94, 261.63]),
        (2.3, 5.3, [87.31, 130.81, 164.81, 220.00, 261.63]),
        (4.9, 7.9, [130.81, 196.00, 246.94, 293.66, 329.63]),
        (7.4, 10.0, [82.41, 123.47, 164.81, 196.00, 246.94]),
    ]

    for start, end, freqs in chords:
        dur = end - start
        mask = (t >= start) & (t < end)
        lt = t[mask] - start
        env = np.minimum(lt / 0.45, 1.0) * np.minimum((dur - lt) / 0.55, 1.0)
        env = np.sin(env * math.pi / 2.0)

        pad_l = np.zeros_like(lt)
        pad_r = np.zeros_like(lt)
        for i, f in enumerate(freqs):
            detune = 0.0038 * (1 if i % 2 == 0 else -1)
            # Soft layered sine + subtle second harmonic
            w_l = np.sin(2.0 * math.pi * f * (1.0 - detune) * lt) + 0.22 * np.sin(2.0 * math.pi * 2.0 * f * lt)
            w_r = np.sin(2.0 * math.pi * f * (1.0 + detune) * lt) + 0.22 * np.sin(2.0 * math.pi * 2.0 * f * lt)
            gain = 0.065 if i > 0 else 0.095
            pan = 0.35 + 0.3 * (i / max(1, len(freqs) - 1))
            pad_l += w_l * gain * (1.0 - pan * 0.35)
            pad_r += w_r * gain * (0.65 + pan * 0.35)

        left[mask] += pad_l * env
        right[mask] += pad_r * env

    # Subtle 120 BPM sub pulse (every 0.5s from 0.5s to 9.0s)
    for beat_t in np.arange(0.5, 9.2, 0.5):
        start_i = int(beat_t * SAMPLE_RATE)
        pulse_len = int(0.32 * SAMPLE_RATE)
        end_i = min(n, start_i + pulse_len)
        pt = np.arange(end_i - start_i, dtype=np.float64) / SAMPLE_RATE
        # Gentle pitch drop sine kick
        f_inst = 46.0 + 75.0 * np.exp(-pt * 24.0)
        phase = 2.0 * math.pi * np.cumsum(f_inst) / SAMPLE_RATE
        env = np.exp(-pt * 9.5) * np.minimum(pt / 0.004, 1.0)
        amp = 0.22 if (round(beat_t * 2) % 2 == 0) else 0.12
        sig = np.sin(phase) * env * amp
        left[start_i:end_i] += sig
        right[start_i:end_i] += sig

    # Delicate stereo arpeggio ticks for motion sparkle
    arp_notes = [523.25, 659.25, 783.99, 987.77, 659.25, 783.99, 1046.50, 783.99]
    for idx, arp_t in enumerate(np.arange(0.25, 9.1, 0.25)):
        start_i = int(arp_t * SAMPLE_RATE)
        note_len = int(0.38 * SAMPLE_RATE)
        end_i = min(n, start_i + note_len)
        nt = np.arange(end_i - start_i, dtype=np.float64) / SAMPLE_RATE
        f = arp_notes[idx % len(arp_notes)]
        env = np.exp(-nt * 9.0) * np.minimum(nt / 0.005, 1.0)
        tone = (np.sin(2.0 * math.pi * f * nt) + 0.25 * np.sin(2.0 * math.pi * 2.0 * f * nt)) * env * 0.045
        if idx % 2 == 0:
            left[start_i:end_i] += tone * 0.85
            right[start_i:end_i] += tone * 0.45
        else:
            left[start_i:end_i] += tone * 0.45
            right[start_i:end_i] += tone * 0.85

    # Intro shimmer chime at 0.12s
    for chime_t, freqs, amp in [
        (0.12, [440.0, 659.25, 880.0, 1318.5], 0.075),
        (7.70, [329.63, 493.88, 659.25, 987.77], 0.085),
    ]:
        start_i = int(chime_t * SAMPLE_RATE)
        clen = int(2.0 * SAMPLE_RATE)
        end_i = min(n, start_i + clen)
        ct = np.arange(end_i - start_i, dtype=np.float64) / SAMPLE_RATE
        for j, f in enumerate(freqs):
            env = np.exp(-ct * (2.0 + j * 0.35)) * np.minimum(ct / 0.008, 1.0)
            sig = np.sin(2.0 * math.pi * f * ct) * env * amp / (1.0 + j * 0.25)
            left[start_i:end_i] += sig * (0.9 if j % 2 == 0 else 0.65)
            right[start_i:end_i] += sig * (0.65 if j % 2 == 0 else 0.9)

    # Transition whooshes aligned to scene transitions
    sos_bp = butter(4, [240, 2600], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    for w_center in [2.45, 5.45, 7.65]:
        w_dur = 0.68
        start_i = max(0, int((w_center - w_dur * 0.5) * SAMPLE_RATE))
        end_i = min(n, int((w_center + w_dur * 0.5) * SAMPLE_RATE))
        wlen = end_i - start_i
        noise = rng.standard_normal(wlen)
        filtered = sosfilt(sos_bp, noise)
        wt = np.linspace(0.0, 1.0, wlen)
        env = np.sin(wt * math.pi) ** 2.2
        # Stereo sweep L -> R
        pan_r = np.clip(wt, 0.1, 0.9)
        pan_l = 1.0 - pan_r
        left[start_i:end_i] += filtered * env * 0.16 * pan_l
        right[start_i:end_i] += filtered * env * 0.16 * pan_r

    # Master low-pass smoothing & gentle fade-in / fade-out
    sos_lp = butter(2, 6800, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    left = sosfilt(sos_lp, left)
    right = sosfilt(sos_lp, right)

    master_env = np.ones(n, dtype=np.float64)
    fi = int(0.18 * SAMPLE_RATE)
    fo = int(0.65 * SAMPLE_RATE)
    master_env[:fi] = np.linspace(0.0, 1.0, fi)
    master_env[-fo:] = np.linspace(1.0, 0.0, fo) ** 1.6
    left *= master_env
    right *= master_env

    # Soft saturation + peak normalization (-1.0 dBFS ≈ 0.891)
    left = np.tanh(left * 1.15)
    right = np.tanh(right * 1.15)
    peak = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1e-9)
    scale = 0.86 / peak
    left *= scale
    right *= scale

    stereo = np.stack([left, right], axis=1)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())

    # Compute per-frame normalized RMS for equalizer visualization
    samples_per_frame = SAMPLE_RATE // FPS
    rms_list = []
    mono = 0.5 * (left + right)
    for fi_idx in range(TOTAL_FRAMES):
        chunk = mono[fi_idx * samples_per_frame : (fi_idx + 1) * samples_per_frame]
        rms_list.append(float(np.sqrt(np.mean(chunk * chunk) + 1e-12)))
    rms_arr = np.array(rms_list, dtype=np.float32)
    rms_arr = np.clip(rms_arr / (float(np.max(rms_arr)) + 1e-9), 0.0, 1.0)
    return rms_arr


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    cx: float,
    y: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: float = 0.0,
) -> float:
    """Draw centered text with explicit letter spacing (tracking)."""
    if tracking == 0.0:
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        draw.text((cx - w / 2.0, y), text, font=font, fill=fill)
        return w

    widths = []
    for ch in text:
        bb = draw.textbbox((0, 0), ch, font=font)
        widths.append(max(0.0, bb[2] - bb[0]) if ch != " " else font.size * 0.34)
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x = cx - total_w / 2.0
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + tracking
    return total_w


def create_gradient_text_layer(
    size: tuple[int, int],
    cx: float,
    y: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    c1: tuple[int, int, int],
    c2: tuple[int, int, int],
    alpha: float = 1.0,
    tracking: float = 0.0,
) -> Image.Image:
    """Render horizontally gradient-filled text with smooth alpha."""
    mask = Image.new("L", size, 0)
    mdraw = ImageDraw.Draw(mask)
    draw_tracked_text(mdraw, cx, y, text, font, (255,), tracking=tracking)

    # Compute tight bounding box for fast gradient fill
    bbox = mask.getbbox()
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    if bbox is None or alpha <= 0.001:
        return out

    x0, y0, x1, y1 = bbox
    gw = max(1, x1 - x0)
    gh = max(1, y1 - y0)
    xs = np.linspace(0.0, 1.0, gw, dtype=np.float32)[None, :]
    grad = np.zeros((gh, gw, 4), dtype=np.uint8)
    for ch in range(3):
        grad[:, :, ch] = np.clip(c1[ch] * (1.0 - xs) + c2[ch] * xs, 0, 255).astype(np.uint8)
    crop_mask = np.array(mask.crop(bbox), dtype=np.float32) * alpha
    grad[:, :, 3] = np.clip(crop_mask, 0, 255).astype(np.uint8)
    out.paste(Image.fromarray(grad, mode="RGBA"), (x0, y0))
    return out


class Phase1Renderer:
    def __init__(self) -> None:
        self.font_black = find_font("Inter", "Black")
        self.font_bold = find_font("Inter", "Bold")
        self.font_medium = find_font("Inter", "Medium")
        self.font_mono = find_font("DejaVu Sans Mono", "Bold")

        # Font cache
        self.f_hero_lg = ImageFont.truetype(self.font_black, 128)
        self.f_hero_md = ImageFont.truetype(self.font_black, 102)
        self.f_title_sub = ImageFont.truetype(self.font_bold, 66)
        self.f_scene_h = ImageFont.truetype(self.font_black, 74)
        self.f_badge = ImageFont.truetype(self.font_mono, 26)
        self.f_tag = ImageFont.truetype(self.font_medium, 30)
        self.f_card_title = ImageFont.truetype(self.font_bold, 38)
        self.f_card_sub = ImageFont.truetype(self.font_mono, 24)
        self.f_tiny = ImageFont.truetype(self.font_mono, 22)

        # Precompute vertical base gradient and vignette at half-res (fast blend!)
        yy = np.linspace(0.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
        bg_row = (BG_TOP[None, :] * (1.0 - yy) + BG_BOT[None, :] * yy)  # (H, 3)
        self.base_bg = np.broadcast_to(bg_row[:, None, :], (HEIGHT, WIDTH, 3)).copy()

        # Precompute coordinate grids at 1/4 resolution for smooth glowing orbs
        self.qw = WIDTH // 4
        self.qh = HEIGHT // 4
        qx = np.linspace(0.0, 1.0, self.qw, dtype=np.float32)[None, :]
        qy = np.linspace(0.0, 1.0, self.qh, dtype=np.float32)[:, None]
        self.qx = qx
        self.qy = qy

        # Vignette factor (1.0 in center, 0.56 in far corners)
        dx = (qx - 0.5) * 1.45
        dy = (qy - 0.5) * 1.15
        vig_q = np.clip(1.0 - 0.48 * (dx * dx + dy * dy), 0.50, 1.0)
        self.vignette = np.array(
            Image.fromarray((vig_q * 255).astype(np.uint8), mode="L").resize(
                (WIDTH, HEIGHT), Image.Resampling.BILINEAR
            ),
            dtype=np.float32,
        )[:, :, None] / 255.0

        # Deterministic floating dust particles
        rng = np.random.default_rng(7)
        self.particles = []
        for _ in range(52):
            self.particles.append(
                {
                    "x": float(rng.uniform(0.04, 0.96)),
                    "y": float(rng.uniform(0.0, 1.0)),
                    "speed": float(rng.uniform(0.022, 0.068)),
                    "radius": float(rng.uniform(1.8, 5.2)),
                    "alpha": float(rng.uniform(0.18, 0.62)),
                    "phase": float(rng.uniform(0.0, math.tau)),
                    "color": CYAN if rng.random() > 0.38 else INDIGO,
                }
            )

        # Equalizer bar phases
        self.eq_weights = np.array(
            [0.35 + 0.65 * math.sin((i / 27.0) * math.pi) for i in range(28)],
            dtype=np.float32,
        )

    def make_background(self, t: float, pulse: float) -> Image.Image:
        """Animated obsidian backdrop with drifting luminous cyan/indigo orbs."""
        # Orb 1: Cyan top-left drifting toward center-right
        o1x = 0.28 + 0.16 * math.sin(t * 0.62)
        o1y = 0.30 + 0.08 * math.cos(t * 0.48)
        d1 = ((self.qx - o1x) * 1.1) ** 2 + ((self.qy - o1y) * 1.95) ** 2
        g1 = np.exp(-d1 * 7.2) * (0.28 + 0.09 * pulse)

        # Orb 2: Indigo bottom-right drifting upward
        o2x = 0.72 + 0.14 * math.cos(t * 0.54)
        o2y = 0.68 + 0.09 * math.sin(t * 0.44)
        d2 = ((self.qx - o2x) * 1.1) ** 2 + ((self.qy - o2y) * 1.95) ** 2
        g2 = np.exp(-d2 * 6.5) * (0.30 + 0.10 * pulse)

        # Orb 3: Soft Violet core glow
        o3x = 0.50 + 0.09 * math.sin(t * 0.85 + 1.2)
        o3y = 0.48 + 0.06 * math.cos(t * 0.7)
        d3 = ((self.qx - o3x) * 1.15) ** 2 + ((self.qy - o3y) * 1.95) ** 2
        g3 = np.exp(-d3 * 9.5) * (0.16 + 0.07 * pulse)

        glow_q = np.zeros((self.qh, self.qw, 3), dtype=np.float32)
        glow_q[:, :, 0] = g1 * CYAN[0] + g2 * INDIGO[0] + g3 * VIOLET[0]
        glow_q[:, :, 1] = g1 * CYAN[1] + g2 * INDIGO[1] + g3 * VIOLET[1]
        glow_q[:, :, 2] = g1 * CYAN[2] + g2 * INDIGO[2] + g3 * VIOLET[2]
        glow_q = np.clip(glow_q, 0, 255).astype(np.uint8)
        glow = np.array(
            Image.fromarray(glow_q, mode="RGB").resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR),
            dtype=np.float32,
        )

        frame_rgb = np.clip((self.base_bg + glow) * self.vignette, 0, 255).astype(np.uint8)
        img = Image.fromarray(frame_rgb, mode="RGB").convert("RGBA")

        # Subtle drifting blueprint grid & depth particles on an overlay
        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        grid_step = 90
        y_off = (t * 28.0) % grid_step
        x_off = (t * 10.0) % grid_step
        for x in range(int(-grid_step + x_off), WIDTH + grid_step, grid_step):
            d.line([(x, 0), (x, HEIGHT)], fill=(148, 163, 184, 13), width=1)
        for y in range(int(-grid_step + y_off), HEIGHT + grid_step, grid_step):
            d.line([(0, y), (WIDTH, y)], fill=(148, 163, 184, 13), width=1)

        # Floating depth particles
        for p in self.particles:
            py = ((p["y"] - t * p["speed"]) % 1.0) * HEIGHT
            px = (p["x"] + 0.018 * math.sin(t * 1.1 + p["phase"])) * WIDTH
            twinkle = 0.65 + 0.35 * math.sin(t * 2.6 + p["phase"])
            a = int(255 * p["alpha"] * twinkle)
            r = p["radius"]
            col = (*p["color"], a)
            d.ellipse((px - r, py - r, px + r, py + r), fill=col)

        # Subtle top & bottom framing hairlines (social-safe chrome)
        d.line([(72, 118), (WIDTH - 72, 118)], fill=(56, 189, 248, 60), width=2)
        d.line([(72, HEIGHT - 118), (WIDTH - 72, HEIGHT - 118)], fill=(99, 102, 241, 60), width=2)

        # Persistent subtle header meta
        draw_tracked_text(
            d, WIDTH / 2, 72, "SAQIB STUDIO  ·  AI VIDEO ENGINE 1.0",
            self.f_tiny, (148, 163, 184, 165), tracking=3.5
        )
        # Live timecode footer
        sec = int(t)
        fr = int((t - sec) * FPS)
        tc = f"TC 00:00:{sec:02d}:{fr:02d}  ·  1080×1920  ·  30 FPS"
        draw_tracked_text(
            d, WIDTH / 2, HEIGHT - 96, tc,
            self.f_tiny, (148, 163, 184, 145), tracking=2.5
        )

        # Thin progress indicator along bottom rail
        prog = clamp(t / DURATION)
        bar_w = WIDTH - 144
        d.line([(72, HEIGHT - 118), (72 + bar_w * prog, HEIGHT - 118)], fill=(56, 189, 248, 220), width=3)

        return Image.alpha_composite(img, ov)

    def render_scene1(self, t: float, pulse: float) -> Image.Image:
        """Scene 1 (0.0s – 2.8s): Precision orbital reveal & kinetic intro."""
        layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        cx, cy = WIDTH / 2, HEIGHT * 0.44

        enter = ease_out_expo(seg(t, 0.0, 0.95))
        exit_p = ease_in_out_cubic(seg(t, 2.25, 2.75))
        alpha_master = (1.0 - exit_p)

        if alpha_master <= 0.001:
            return layer

        # Rotating concentric orbital rings drawing on smoothly
        rot = t * 52.0
        for idx, (base_r, w, col, span, speed_mul) in enumerate([
            (310, 4, CYAN, 250 * enter, 1.0),
            (258, 3, INDIGO, 210 * enter, -1.35),
            (204, 2, VIOLET, 165 * enter, 1.8),
        ]):
            r = base_r * (0.86 + 0.14 * enter + 0.015 * pulse + 0.08 * exit_p)
            a = int(205 * alpha_master * (0.68 + 0.25 * (idx == 0)))
            start_ang = rot * speed_mul + idx * 65
            d.arc((cx - r, cy - r, cx + r, cy + r), start_ang, start_ang + span, fill=(*col, a), width=w)

        # Central pulsing core dot & reticle
        core_r = 16 + 7 * pulse
        d.ellipse(
            (cx - core_r * 2.2, cy - core_r * 2.2, cx + core_r * 2.2, cy + core_r * 2.2),
            fill=(*CYAN, int(48 * alpha_master)),
        )
        d.ellipse(
            (cx - core_r, cy - core_r, cx + core_r, cy + core_r),
            fill=(*WHITE, int(235 * alpha_master)),
        )
        # Crosshair ticks
        tick_r = 355 + 18 * pulse
        tick_a = int(130 * alpha_master * enter)
        for ang_deg in [0, 90, 180, 270]:
            rad = math.radians(ang_deg + t * 18.0)
            x0, y0 = cx + math.cos(rad) * (tick_r - 22), cy + math.sin(rad) * (tick_r - 22)
            x1, y1 = cx + math.cos(rad) * (tick_r + 12), cy + math.sin(rad) * (tick_r + 12)
            d.line([(x0, y0), (x1, y1)], fill=(*CYAN, tick_a), width=3)

        # Horizontal laser sweep line
        sweep_p = ease_out_cubic(seg(t, 0.2, 1.35))
        lw = 760 * sweep_p
        d.line([(cx - lw / 2, cy + 405), (cx + lw / 2, cy + 405)], fill=(*CYAN, int(215 * alpha_master)), width=3)

        # Badge pill
        b_p = ease_out_cubic(seg(t, 0.18, 0.72))
        by = cy + 455 + (1.0 - b_p) * 42 - exit_p * 24
        ba = alpha_master * b_p
        pill_w, pill_h = 560, 62
        d.rounded_rectangle(
            (cx - pill_w / 2, by, cx + pill_w / 2, by + pill_h),
            radius=31,
            fill=(15, 23, 42, int(210 * ba)),
            outline=(*CYAN, int(190 * ba)),
            width=2,
        )
        draw_tracked_text(
            d, cx, by + 17, "PHASE 1  ·  FOUNDATION 1.0",
            self.f_badge, (*CYAN, int(255 * ba)), tracking=3.2
        )

        # Staggered kinetic lines
        l1_p = ease_out_cubic(seg(t, 0.42, 1.05))
        l1_y = cy + 560 + (1.0 - l1_p) * 60 - exit_p * 45
        draw_tracked_text(
            d, cx, l1_y, "INITIALIZING",
            self.f_scene_h, (*WHITE, int(255 * alpha_master * l1_p)), tracking=8.0
        )

        l2_p = ease_out_cubic(seg(t, 0.65, 1.25))
        l2_y = cy + 654 + (1.0 - l2_p) * 60 - exit_p * 45
        grad_l2 = create_gradient_text_layer(
            (WIDTH, HEIGHT), cx, l2_y, "CORE SYSTEM",
            self.f_scene_h, CYAN, INDIGO, alpha=alpha_master * l2_p, tracking=6.0
        )
        layer = Image.alpha_composite(layer, grad_l2)
        return layer

    def render_scene2(self, t: float, pulse: float, energy: float) -> Image.Image:
        """Scene 2 (2.35s – 5.8s): Hero brand title — SAQIB AI VIDEO GENERATION."""
        layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        cx, cy = WIDTH / 2, HEIGHT * 0.44

        enter = ease_out_expo(seg(t, 2.35, 3.15))
        exit_p = ease_in_out_cubic(seg(t, 5.25, 5.75))
        alpha_master = enter * (1.0 - exit_p)

        if alpha_master <= 0.001:
            return layer

        # Soft drifting horizontal offset on exit for sleek wipe feel
        x_shift = -exit_p * 110.0

        # Geometric diamond / prism aura behind hero typography
        hex_r = 390 + 18 * pulse + 30 * exit_p
        pts = []
        for i in range(6):
            ang = math.radians(60 * i + t * 14.0 - 30)
            pts.append((cx + x_shift + math.cos(ang) * hex_r, cy - 30 + math.sin(ang) * hex_r))
        d.polygon(pts, outline=(*INDIGO, int(110 * alpha_master)), width=3)

        inner_r = 328 + 10 * pulse
        pts2 = []
        for i in range(6):
            ang = math.radians(60 * i - t * 20.0)
            pts2.append((cx + x_shift + math.cos(ang) * inner_r, cy - 30 + math.sin(ang) * inner_r))
        d.polygon(pts2, outline=(*CYAN, int(90 * alpha_master)), width=2)

        # Eyebrow line
        ey_p = ease_out_cubic(seg(t, 2.48, 3.05))
        draw_tracked_text(
            d, cx + x_shift, cy - 295 + (1.0 - ey_p) * 28,
            "NEXT-GENERATION CREATIVE ENGINE",
            self.f_badge, (*SLATE, int(230 * alpha_master * ey_p)), tracking=4.5
        )

        # Hero Word 1: SAQIB
        w1_p = ease_out_back(seg(t, 2.55, 3.22))
        w1_y = cy - 220 + (1.0 - clamp(w1_p)) * 75
        draw_tracked_text(
            d, cx + x_shift, w1_y, "SAQIB",
            self.f_hero_lg, (*WHITE, int(255 * alpha_master * clamp(seg(t, 2.55, 2.95)))), tracking=16.0
        )

        # Hero Word 2: AI VIDEO (gradient with subtle glow halo)
        w2_p = ease_out_cubic(seg(t, 2.75, 3.40))
        w2_y = cy - 68 + (1.0 - w2_p) * 70
        grad_ai = create_gradient_text_layer(
            (WIDTH, HEIGHT), cx + x_shift, w2_y, "AI VIDEO",
            self.f_hero_md, CYAN, VIOLET, alpha=alpha_master * w2_p, tracking=10.0
        )
        # Subtle glow copy behind text
        glow_ai = grad_ai.filter(ImageFilter.GaussianBlur(radius=14))
        layer = Image.alpha_composite(layer, glow_ai)
        layer = Image.alpha_composite(layer, grad_ai)
        d = ImageDraw.Draw(layer)

        # Hero Word 3: GENERATION
        w3_p = ease_out_cubic(seg(t, 2.96, 3.58))
        w3_y = cy + 62 + (1.0 - w3_p) * 58
        draw_tracked_text(
            d, cx + x_shift, w3_y, "GENERATION",
            self.f_title_sub, (*WHITE, int(245 * alpha_master * w3_p)), tracking=14.0
        )

        # Expanding divider accent bar
        div_p = ease_out_expo(seg(t, 3.15, 3.85))
        dw = 560 * div_p
        dy = cy + 165
        d.line([(cx + x_shift - dw / 2, dy), (cx + x_shift + dw / 2, dy)], fill=(*CYAN, int(225 * alpha_master)), width=4)

        # Sub-tagline
        tg_p = ease_out_cubic(seg(t, 3.30, 3.92))
        draw_tracked_text(
            d, cx + x_shift, cy + 205 + (1.0 - tg_p) * 26,
            "REELS  ·  SHORTS  ·  MOTION  ·  3D",
            self.f_tag, (*SLATE, int(240 * alpha_master * tg_p)), tracking=5.0
        )

        # Audio-reactive visualizer waveform
        eq_p = ease_out_cubic(seg(t, 3.1, 3.7))
        num_bars = len(self.eq_weights)
        bar_w = 13
        gap = 10
        total_eq_w = num_bars * bar_w + (num_bars - 1) * gap
        eq_x0 = cx + x_shift - total_eq_w / 2
        eq_base_y = cy + 420
        for i in range(num_bars):
            wave_mod = 0.55 + 0.45 * math.sin(t * 9.5 + i * 0.52)
            h = (22.0 + 135.0 * self.eq_weights[i] * (0.35 * wave_mod + 0.65 * energy)) * eq_p
            bx = eq_x0 + i * (bar_w + gap)
            ratio = i / max(1, num_bars - 1)
            col = (
                int(CYAN[0] * (1.0 - ratio) + VIOLET[0] * ratio),
                int(CYAN[1] * (1.0 - ratio) + VIOLET[1] * ratio),
                int(CYAN[2] * (1.0 - ratio) + VIOLET[2] * ratio),
                int(225 * alpha_master),
            )
            d.rounded_rectangle((bx, eq_base_y - h / 2, bx + bar_w, eq_base_y + h / 2), radius=6, fill=col)

        return layer

    def render_scene3(self, t: float, pulse: float) -> Image.Image:
        """Scene 3 (5.30s – 8.0s): Verified architecture & export specs telemetry cards."""
        layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        cx = WIDTH / 2

        enter = ease_out_cubic(seg(t, 5.30, 5.82))
        exit_p = ease_in_out_cubic(seg(t, 7.45, 7.95))
        alpha_master = enter * (1.0 - exit_p)

        if alpha_master <= 0.001:
            return layer

        # Header
        hy = 340 + (1.0 - enter) * 45 - exit_p * 30
        draw_tracked_text(
            d, cx, hy, "SYSTEM ARCHITECTURE",
            self.f_badge, (*CYAN, int(235 * alpha_master)), tracking=5.0
        )
        draw_tracked_text(
            d, cx, hy + 56, "BUILD READY",
            self.f_scene_h, (*WHITE, int(255 * alpha_master)), tracking=7.0
        )

        # Telemetry cards
        cards = [
            ("RESOLUTION", "1080 × 1920  ·  9:16 VERTICAL", CYAN),
            ("ENCODING", "30 FPS  ·  H.264 MP4 + AAC AUDIO", INDIGO),
            ("STRUCTURE", "16 MODULAR DIRECTORIES INITIALIZED", EMERALD),
            ("ENGINE SLOTS", "15 EXTERNAL REPOS  ·  PHASE 2 READY", VIOLET),
        ]

        card_w = 880
        card_h = 152
        start_y = 595
        gap_y = 38

        for i, (title, subtitle, accent) in enumerate(cards):
            cp = ease_out_expo(seg(t, 5.45 + i * 0.16, 6.10 + i * 0.16))
            ca = alpha_master * clamp(seg(t, 5.45 + i * 0.16, 5.85 + i * 0.16))
            dir_sign = -1 if i % 2 == 0 else 1
            ox = dir_sign * (1.0 - cp) * 140.0
            oy = start_y + i * (card_h + gap_y) - exit_p * 35.0
            x0 = cx - card_w / 2 + ox
            x1 = x0 + card_w

            # Card glass background
            d.rounded_rectangle(
                (x0, oy, x1, oy + card_h),
                radius=26,
                fill=(13, 19, 36, int(218 * ca)),
                outline=(*accent, int(135 * ca)),
                width=2,
            )
            # Left vertical accent pill
            d.rounded_rectangle(
                (x0 + 26, oy + 32, x0 + 36, oy + card_h - 32),
                radius=5,
                fill=(*accent, int(245 * ca)),
            )
            # Status indicator dot on right
            dot_r = 8 + 2.5 * pulse
            d.ellipse(
                (x1 - 54 - dot_r, oy + card_h / 2 - dot_r, x1 - 54 + dot_r, oy + card_h / 2 + dot_r),
                fill=(*accent, int(230 * ca)),
            )
            d.text((x0 + 68, oy + 34), title, font=self.f_card_title, fill=(*WHITE, int(255 * ca)))
            d.text((x0 + 68, oy + 92), subtitle, font=self.f_card_sub, fill=(*SLATE, int(235 * ca)))

        # Animated foundation readiness bar
        bar_p = ease_in_out_cubic(seg(t, 5.85, 7.15))
        bar_y = 1410 - exit_p * 35.0
        bar_w = 880
        bx0 = cx - bar_w / 2
        d.text((bx0, bar_y - 46), "FOUNDATION PIPELINE CHECK", font=self.f_tiny, fill=(*SLATE, int(220 * alpha_master)))
        pct_text = f"{int(bar_p * 100)}%"
        pb = d.textbbox((0, 0), pct_text, font=self.f_tiny)
        d.text((bx0 + bar_w - (pb[2] - pb[0]), bar_y - 46), pct_text, font=self.f_tiny, fill=(*CYAN, int(245 * alpha_master)))

        d.rounded_rectangle(
            (bx0, bar_y, bx0 + bar_w, bar_y + 18),
            radius=9,
            fill=(30, 41, 59, int(210 * alpha_master)),
        )
        fill_w = max(18.0, bar_w * bar_p)
        d.rounded_rectangle(
            (bx0, bar_y, bx0 + fill_w, bar_y + 18),
            radius=9,
            fill=(*CYAN, int(240 * alpha_master)),
        )
        # Glowing head dot on progress bar
        head_x = bx0 + fill_w
        d.ellipse((head_x - 16, bar_y - 7, head_x + 16, bar_y + 25), fill=(*WHITE, int(210 * alpha_master)))

        return layer

    def render_scene4(self, t: float, pulse: float) -> Image.Image:
        """Scene 4 (7.55s – 10.0s): Signature lockup outro with radiating ring."""
        layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        cx, cy = WIDTH / 2, HEIGHT * 0.46

        enter = ease_out_expo(seg(t, 7.55, 8.28))
        fade_out = 1.0 - ease_in_out_cubic(seg(t, 9.48, 10.0))
        alpha_master = enter * fade_out

        if alpha_master <= 0.001:
            return layer

        # Expanding shockwave rings
        for offset in [0.0, 0.42]:
            rp = seg(t - offset, 7.62, 9.40)
            if 0.0 < rp < 1.0:
                rr = 90 + rp * 540
                ra = int((1.0 - rp) ** 1.7 * 155 * fade_out)
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(*CYAN, ra), width=4)

        # Clean emblem circle
        em_r = 92 + 6 * pulse
        em_y = cy - 220
        d.ellipse(
            (cx - em_r, em_y - em_r, cx + em_r, em_y + em_r),
            fill=(15, 23, 42, int(225 * alpha_master)),
            outline=(*CYAN, int(235 * alpha_master)),
            width=4,
        )
        # Play-triangle mark inside emblem (centered optically)
        tri = [
            (cx - 24, em_y - 36),
            (cx - 24, em_y + 36),
            (cx + 38, em_y),
        ]
        d.polygon(tri, fill=(*WHITE, int(250 * alpha_master)))

        # Brand Lockup
        t1_y = cy - 68 + (1.0 - enter) * 44
        draw_tracked_text(
            d, cx, t1_y, "SAQIB",
            self.f_hero_md, (*WHITE, int(255 * alpha_master)), tracking=14.0
        )
        grad_t2 = create_gradient_text_layer(
            (WIDTH, HEIGHT), cx, t1_y + 118, "AI VIDEO",
            self.f_scene_h, CYAN, INDIGO, alpha=alpha_master, tracking=9.0
        )
        layer = Image.alpha_composite(layer, grad_t2)
        d = ImageDraw.Draw(layer)
        draw_tracked_text(
            d, cx, t1_y + 206, "GENERATION",
            self.f_title_sub, (*WHITE, int(240 * alpha_master)), tracking=12.0
        )

        # Verified badge pill
        py = cy + 280 + (1.0 - enter) * 32
        pw, ph = 620, 66
        d.rounded_rectangle(
            (cx - pw / 2, py, cx + pw / 2, py + ph),
            radius=33,
            fill=(6, 78, 59, int(110 * alpha_master)),
            outline=(*EMERALD, int(215 * alpha_master)),
            width=2,
        )
        draw_tracked_text(
            d, cx, py + 19, "✓  FOUNDATION VERIFIED  ·  V1.0",
            self.f_badge, (*EMERALD, int(255 * alpha_master)), tracking=3.2
        )

        return layer

    def render_transition_flash(self, t: float) -> float:
        """Brief subtle luminous flare across scene transition peaks."""
        flash = 0.0
        for tc in [2.45, 5.45, 7.65]:
            dist = abs(t - tc)
            if dist < 0.22:
                flash = max(flash, (1.0 - dist / 0.22) ** 2.4 * 0.24)
        return flash

    def render_frame(self, frame_idx: int, audio_energy: float) -> bytes:
        t = frame_idx / float(FPS)
        pulse = smooth_pulse(t, period=0.5)

        canvas = self.make_background(t, pulse)

        if t < 2.80:
            canvas = Image.alpha_composite(canvas, self.render_scene1(t, pulse))
        if 2.30 <= t < 5.80:
            canvas = Image.alpha_composite(canvas, self.render_scene2(t, pulse, audio_energy))
        if 5.25 <= t < 8.00:
            canvas = Image.alpha_composite(canvas, self.render_scene3(t, pulse))
        if t >= 7.50:
            canvas = Image.alpha_composite(canvas, self.render_scene4(t, pulse))

        rgb = np.array(canvas.convert("RGB"), dtype=np.float32)

        # Subtle luminous transition flash
        flash = self.render_transition_flash(t)
        if flash > 0.001:
            tint = np.array([56.0, 189.0, 248.0], dtype=np.float32)
            rgb = np.clip(rgb + tint * flash, 0, 255)

        # Clean fade to obsidian at very start (0.18s) and very end (0.35s)
        if t < 0.18:
            rgb *= ease_out_cubic(t / 0.18)
        elif t > 9.65:
            rgb *= 1.0 - ease_in_out_cubic((t - 9.65) / 0.35)

        return np.clip(rgb, 0, 255).astype(np.uint8).tobytes()


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    renderer = Phase1Renderer()

    print(f"Fonts: black={renderer.font_black} bold={renderer.font_bold} mono={renderer.font_mono}")
    with tempfile.TemporaryDirectory(prefix="saqib_p1_") as td:
        wav_path = Path(td) / "score.wav"
        print("Synthesizing stereo background audio (48 kHz, 10.0s)...")
        rms_energy = synthesize_audio(wav_path)

        ffmpeg_cmd = [
            "ffmpeg",
            "-y",
            "-loglevel", "error",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "rgb24",
            "-s", f"{WIDTH}x{HEIGHT}",
            "-r", str(FPS),
            "-i", "-",
            "-i", str(wav_path),
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-profile:v", "high",
            "-level", "4.2",
            "-r", str(FPS),
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", str(SAMPLE_RATE),
            "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            str(OUTPUT_PATH),
        ]

        print(f"Rendering {TOTAL_FRAMES} frames ({WIDTH}x{HEIGHT} @ {FPS} fps) -> {OUTPUT_PATH.relative_to(REPO_ROOT)}")
        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for idx in range(TOTAL_FRAMES):
                raw = renderer.render_frame(idx, float(rms_energy[idx]))
                proc.stdin.write(raw)
                if (idx + 1) % 60 == 0 or idx == TOTAL_FRAMES - 1:
                    print(f"  Frame {idx + 1}/{TOTAL_FRAMES} ({(idx + 1) / FPS:.1f}s)")
            proc.stdin.close()
        except Exception:
            proc.kill()
            raise
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")

    size_mb = OUTPUT_PATH.stat().st_size / (1024 * 1024)
    print(f"Done: {OUTPUT_PATH} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
