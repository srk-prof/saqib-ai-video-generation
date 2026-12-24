#!/usr/bin/env python3
"""
SAQIB AI VIDEO GENERATION 1.0 — Phase 2 End-to-End Core Editing Engine Pipeline

Builds an actual 15.0s 1080x1920 (9:16) 30 FPS H.264/AAC demonstration video
combining ALL Phase 2 capabilities:
  1. Renders 3 genuine animated motion-graphics video clips (6.0s each)
  2. Cuts each clip precisely to 5.4s using kajisho5/ffmpeg-skill cut.py
  3. Applies custom 3D LUT color grading (templates/luts/saqib_dark_cinema.cube)
  4. Joins clips with smooth FFmpeg xfade transitions (0.6s overlap -> exact 15.0s)
  5. Synthesizes spoken English narration (espeak-ng) + dark electronic music bed
  6. Transcribes the actual narration locally using OpenAI Whisper -> SRT/VTT/JSON
  7. Burns the Whisper-generated SRT captions onto the vertical video
  8. Normalizes final audio to -14 LUFS EBU R128 using loudness.py
  9. Exports exports/saqib_phase2_demo_1080x1920_30fps.mp4

Zero paid APIs. 100% local open-source pipeline.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import butter, sosfilt

REPO_ROOT = Path(__file__).resolve().parent.parent
FFMPEG_SKILL = REPO_ROOT / ".agents" / "skills" / "ffmpeg-skill" / "scripts"
LUT_PATH = REPO_ROOT / "templates" / "luts" / "saqib_dark_cinema.cube"
OUT_VIDEO = REPO_ROOT / "exports" / "saqib_phase2_demo_1080x1920_30fps.mp4"
TRANSCRIPT_DIR = REPO_ROOT / "reports" / "phase2_transcripts"

WIDTH = 1080
HEIGHT = 1920
FPS = 30
SAMPLE_RATE = 48000

BG_TOP = np.array([7, 10, 18], dtype=np.float32)
BG_BOT = np.array([15, 22, 42], dtype=np.float32)
CYAN = (56, 189, 248)
INDIGO = (99, 102, 241)
VIOLET = (168, 85, 247)
EMERALD = (52, 211, 153)
WHITE = (248, 250, 252)
SLATE = (148, 163, 184)


def run(cmd: list[str], label: str) -> subprocess.CompletedProcess:
    print(f"-> {label}")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout, file=sys.stderr)
        print(res.stderr, file=sys.stderr)
        raise RuntimeError(f"Step failed ({label}) with exit code {res.returncode}")
    return res


def find_font(query: str) -> str:
    res = subprocess.run(["fc-match", "-f", "%{file}", query], capture_output=True, text=True, check=True)
    p = res.stdout.strip()
    if not p or not Path(p).is_file():
        raise RuntimeError(f"Font not found for query: {query}")
    return p


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def seg(t: float, a: float, b: float) -> float:
    return clamp((t - a) / max(1e-6, b - a))


def ease_out_expo(x: float) -> float:
    x = clamp(x)
    return 1.0 if x == 1.0 else 1.0 - 2.0 ** (-10.0 * x)


def ease_out_cubic(x: float) -> float:
    x = clamp(x)
    return 1.0 - (1.0 - x) ** 3


def draw_centered_tracked(
    draw: ImageDraw.ImageDraw, cx: float, y: float, text: str,
    font: ImageFont.FreeTypeFont, fill: tuple[int, int, int, int], tracking: float = 0.0
) -> None:
    if tracking == 0.0:
        bb = draw.textbbox((0, 0), text, font=font)
        draw.text((cx - (bb[2] - bb[0]) / 2.0, y), text, font=font, fill=fill)
        return
    widths = [
        (font.size * 0.34 if ch == " " else max(0.0, draw.textbbox((0, 0), ch, font=font)[2] - draw.textbbox((0, 0), ch, font=font)[0]))
        for ch in text
    ]
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    x = cx - total_w / 2.0
    for ch, cw in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += cw + tracking


def grad_text(
    size: tuple[int, int], cx: float, y: float, text: str, font: ImageFont.FreeTypeFont,
    c1: tuple[int, int, int], c2: tuple[int, int, int], alpha: float = 1.0, tracking: float = 0.0
) -> Image.Image:
    mask = Image.new("L", size, 0)
    md = ImageDraw.Draw(mask)
    draw_centered_tracked(md, cx, y, text, font, (255,), tracking=tracking)
    bb = mask.getbbox()
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    if not bb or alpha <= 0.001:
        return out
    x0, y0, x1, y1 = bb
    xs = np.linspace(0.0, 1.0, max(1, x1 - x0), dtype=np.float32)[None, :]
    arr = np.zeros((max(1, y1 - y0), max(1, x1 - x0), 4), dtype=np.uint8)
    for c in range(3):
        arr[:, :, c] = np.clip(c1[c] * (1.0 - xs) + c2[c] * xs, 0, 255).astype(np.uint8)
    arr[:, :, 3] = np.clip(np.array(mask.crop(bb), dtype=np.float32) * alpha, 0, 255).astype(np.uint8)
    out.paste(Image.fromarray(arr, mode="RGBA"), (x0, y0))
    return out


class ClipRenderer:
    def __init__(self) -> None:
        self.f_black = find_font("Inter:style=Black")
        self.f_bold = find_font("Inter:style=Bold")
        self.f_med = find_font("Inter:style=Medium")
        self.f_mono = find_font("DejaVu Sans Mono:style=Bold")

        self.t_hero = ImageFont.truetype(self.f_black, 114)
        self.t_h1 = ImageFont.truetype(self.f_black, 78)
        self.t_h2 = ImageFont.truetype(self.f_bold, 54)
        self.t_card = ImageFont.truetype(self.f_bold, 38)
        self.t_badge = ImageFont.truetype(self.f_mono, 26)
        self.t_sub = ImageFont.truetype(self.f_mono, 24)
        self.t_tag = ImageFont.truetype(self.f_med, 30)

        yy = np.linspace(0.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
        self.base_bg = np.broadcast_to((BG_TOP[None, :] * (1.0 - yy) + BG_BOT[None, :] * yy)[:, None, :], (HEIGHT, WIDTH, 3)).copy()
        self.qw, self.qh = WIDTH // 4, HEIGHT // 4
        self.qx = np.linspace(0.0, 1.0, self.qw, dtype=np.float32)[None, :]
        self.qy = np.linspace(0.0, 1.0, self.qh, dtype=np.float32)[:, None]

        rng = np.random.default_rng(108)
        self.particles = [
            (
                float(rng.uniform(0.05, 0.95)),
                float(rng.uniform(0.0, 1.0)),
                float(rng.uniform(0.025, 0.065)),
                float(rng.uniform(2.0, 5.0)),
                float(rng.uniform(0.0, math.tau)),
                CYAN if rng.random() > 0.4 else INDIGO,
            )
            for _ in range(44)
        ]

    def bg_frame(self, t_global: float, accent1: tuple[int, int, int], accent2: tuple[int, int, int]) -> Image.Image:
        pulse = math.exp(-((t_global % 0.5) / 0.5) * 5.0)
        o1x = 0.25 + 0.18 * math.sin(t_global * 0.65)
        o1y = 0.28 + 0.09 * math.cos(t_global * 0.50)
        g1 = np.exp(-(((self.qx - o1x) * 1.1) ** 2 + ((self.qy - o1y) * 1.9) ** 2) * 6.5) * (0.30 + 0.09 * pulse)

        o2x = 0.74 + 0.16 * math.cos(t_global * 0.55)
        o2y = 0.66 + 0.10 * math.sin(t_global * 0.45)
        g2 = np.exp(-(((self.qx - o2x) * 1.1) ** 2 + ((self.qy - o2y) * 1.9) ** 2) * 6.2) * (0.30 + 0.10 * pulse)

        glow_q = np.zeros((self.qh, self.qw, 3), dtype=np.float32)
        for c in range(3):
            glow_q[:, :, c] = g1 * accent1[c] + g2 * accent2[c]
        glow = np.array(
            Image.fromarray(np.clip(glow_q, 0, 255).astype(np.uint8), mode="RGB").resize((WIDTH, HEIGHT), Image.Resampling.BILINEAR),
            dtype=np.float32,
        )
        img = Image.fromarray(np.clip(self.base_bg + glow, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Subtle drifting blueprint grid
        step = 96
        yo = (t_global * 32.0) % step
        for x in range(0, WIDTH + step, step):
            d.line([(x, 0), (x, HEIGHT)], fill=(148, 163, 184, 15), width=1)
        for y in range(int(-step + yo), HEIGHT + step, step):
            d.line([(0, y), (WIDTH, y)], fill=(148, 163, 184, 15), width=1)

        for px, py, spd, r, ph, col in self.particles:
            y = ((py - t_global * spd) % 1.0) * HEIGHT
            x = (px + 0.018 * math.sin(t_global * 1.2 + ph)) * WIDTH
            a = int(110 + 95 * (0.5 + 0.5 * math.sin(t_global * 3.0 + ph)))
            d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, a))

        # Top chrome bar
        d.line([(72, 114), (WIDTH - 72, 114)], fill=(*accent1, 80), width=2)
        draw_centered_tracked(d, WIDTH / 2, 68, "SAQIB AI VIDEO GENERATION  ·  PHASE 2", self.t_sub, (*SLATE, 185), tracking=3.2)
        return Image.alpha_composite(img, ov)

    def render_clip(self, clip_id: int, duration: float, out_mp4: Path) -> None:
        n_frames = int(round(duration * FPS))
        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        for fi in range(n_frames):
            t = fi / float(FPS)
            tg = t + clip_id * 4.8
            pulse = math.exp(-((tg % 0.5) / 0.5) * 5.0)
            if clip_id == 0:
                canvas = self.bg_frame(tg, CYAN, INDIGO)
                canvas = self._draw_scene_a(canvas, t, pulse)
            elif clip_id == 1:
                canvas = self.bg_frame(tg, INDIGO, VIOLET)
                canvas = self._draw_scene_b(canvas, t, pulse)
            else:
                canvas = self.bg_frame(tg, EMERALD, CYAN)
                canvas = self._draw_scene_c(canvas, t, pulse)
            proc.stdin.write(np.array(canvas.convert("RGB"), dtype=np.uint8).tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"Failed encoding clip {clip_id}")

    def _draw_scene_a(self, canvas: Image.Image, t: float, pulse: float) -> Image.Image:
        cx, cy = WIDTH / 2, 680
        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        ep = ease_out_expo(seg(t, 0.0, 0.9))

        # Orbital scanner geometry
        for r, w, col, spd in [(280, 4, CYAN, 55), (225, 3, INDIGO, -78), (170, 2, VIOLET, 105)]:
            rr = r * (0.88 + 0.12 * ep + 0.02 * pulse)
            ang = t * spd
            d.arc((cx - rr, cy - rr, cx + rr, cy + rr), ang, ang + 240 * ep, fill=(*col, 210), width=w)
        d.ellipse((cx - 18 - 8 * pulse, cy - 18 - 8 * pulse, cx + 18 + 8 * pulse, cy + 18 + 8 * pulse), fill=(*WHITE, 235))

        # Badge
        by = 1030 + (1.0 - ep) * 40
        d.rounded_rectangle((cx - 280, by, cx + 280, by + 62), radius=31, fill=(15, 23, 42, 220), outline=(*CYAN, 200), width=2)
        draw_centered_tracked(d, cx, by + 17, "PHASE 2  ·  CORE ENGINE", self.t_badge, (*CYAN, 255), tracking=3.2)

        # Kinetic Title
        draw_centered_tracked(d, cx, 1135 + (1.0 - ep) * 55, "SAQIB", self.t_hero, (*WHITE, 255), tracking=14.0)
        canvas = Image.alpha_composite(canvas, ov)
        g = grad_text((WIDTH, HEIGHT), cx, 1268 + (1.0 - ep) * 50, "AI VIDEO", self.t_h1, CYAN, INDIGO, tracking=9.0)
        canvas = Image.alpha_composite(canvas, g.filter(ImageFilter.GaussianBlur(radius=10)))
        canvas = Image.alpha_composite(canvas, g)
        ov2 = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(ov2)
        draw_centered_tracked(d2, cx, 1365, "EDITING SYSTEM", self.t_h2, (*WHITE, 240), tracking=8.0)
        return Image.alpha_composite(canvas, ov2)

    def _draw_scene_b(self, canvas: Image.Image, t: float, pulse: float) -> Image.Image:
        cx = WIDTH / 2
        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        ep = ease_out_cubic(seg(t, 0.0, 0.65))
        draw_centered_tracked(d, cx, 235 + (1.0 - ep) * 35, "4 INTEGRATED REPOSITORIES", self.t_badge, (*CYAN, 245), tracking=4.0)
        draw_centered_tracked(d, cx, 295 + (1.0 - ep) * 35, "LIVE PIPELINE", self.t_h1, (*WHITE, 255), tracking=7.0)

        items = [
            ("YT-DLP", "AUTHORIZED ACQUISITION & METADATA", CYAN),
            ("WHISPER", "MULTILINGUAL HI / EN TRANSCRIPTION", INDIGO),
            ("FFMPEG SKILL", "42 EXECUTABLE EDITING TOOLS", VIOLET),
            ("FFMPEG USAGE", "COMPLEMENTARY RECIPE LIBRARY", EMERALD),
        ]
        y0 = 490
        for i, (title, desc, col) in enumerate(items):
            cp = ease_out_expo(seg(t, 0.15 + i * 0.22, 0.78 + i * 0.22))
            ox = (-1 if i % 2 == 0 else 1) * (1.0 - cp) * 160
            y = y0 + i * 172
            x0, x1 = cx - 440 + ox, cx + 440 + ox
            ca = int(230 * clamp(cp))
            d.rounded_rectangle((x0, y, x1, y + 138), radius=24, fill=(13, 19, 36, int(220 * cp)), outline=(*col, int(170 * cp)), width=2)
            d.rounded_rectangle((x0 + 24, y + 28, x0 + 34, y + 110), radius=5, fill=(*col, ca))
            dot_r = 8 + 2.5 * pulse
            d.ellipse((x1 - 52 - dot_r, y + 69 - dot_r, x1 - 52 + dot_r, y + 69 + dot_r), fill=(*col, ca))
            d.text((x0 + 62, y + 28), title, font=self.t_card, fill=(*WHITE, ca))
            d.text((x0 + 62, y + 82), desc, font=self.t_sub, fill=(*SLATE, ca))

        # Live waveform bar strip
        n_bars = 26
        bw, gap = 14, 12
        tw = n_bars * bw + (n_bars - 1) * gap
        bx0 = cx - tw / 2
        wy = 1320
        for i in range(n_bars):
            env = 0.35 + 0.65 * math.sin((i / (n_bars - 1)) * math.pi)
            h = 26 + 98 * env * (0.4 + 0.6 * abs(math.sin(t * 7.2 + i * 0.48)))
            ratio = i / (n_bars - 1)
            col = (int(CYAN[0] * (1 - ratio) + VIOLET[0] * ratio), int(CYAN[1] * (1 - ratio) + VIOLET[1] * ratio), int(CYAN[2] * (1 - ratio) + VIOLET[2] * ratio), 235)
            d.rounded_rectangle((bx0 + i * (bw + gap), wy - h / 2, bx0 + i * (bw + gap) + bw, wy + h / 2), radius=7, fill=col)

        return Image.alpha_composite(canvas, ov)

    def _draw_scene_c(self, canvas: Image.Image, t: float, pulse: float) -> Image.Image:
        cx, cy = WIDTH / 2, 690
        ov = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        ep = ease_out_expo(seg(t, 0.0, 0.85))
        # Shockwave rings
        for off in [0.0, 0.55]:
            rp = ((t - off) % 2.4) / 2.4
            rr = 110 + rp * 440
            ra = int((1.0 - rp) ** 1.6 * 150)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(*EMERALD, ra), width=4)

        er = 92 + 6 * pulse
        d.ellipse((cx - er, cy - er, cx + er, cy + er), fill=(15, 23, 42, 225), outline=(*EMERALD, 235), width=4)
        d.polygon([(cx - 22, cy - 34), (cx - 22, cy + 34), (cx + 38, cy)], fill=(*WHITE, 250))

        draw_centered_tracked(d, cx, 940 + (1.0 - ep) * 40, "LUT · CUTS · XFADE", self.t_badge, (*CYAN, 240), tracking=4.5)
        draw_centered_tracked(d, cx, 1008 + (1.0 - ep) * 45, "CORE READY", self.t_h1, (*WHITE, 255), tracking=8.0)

        # Animated progress bar reaching 100%
        bp = ease_out_cubic(seg(t, 0.2, 2.2))
        bw = 780
        bx0, by = cx - bw / 2, 1140
        d.rounded_rectangle((bx0, by, bx0 + bw, by + 20), radius=10, fill=(30, 41, 59, 220))
        fw = max(20.0, bw * bp)
        d.rounded_rectangle((bx0, by, bx0 + fw, by + 20), radius=10, fill=(*EMERALD, 245))
        draw_centered_tracked(d, cx, 1185, f"WHISPER CAPTIONS · -14 LUFS · {int(bp * 100)}%", self.t_sub, (*SLATE, 235), tracking=2.8)

        d.rounded_rectangle((cx - 320, 1270, cx + 320, 1336), radius=33, fill=(6, 78, 59, 130), outline=(*EMERALD, 225), width=2)
        draw_centered_tracked(d, cx, 1289, "✓  NEXT: PHASE 3 REMOTION", self.t_badge, (*EMERALD, 255), tracking=2.6)
        return Image.alpha_composite(canvas, ov)


def synthesize_music_bed(wav_path: Path, duration: float = 15.0) -> None:
    """Synthesize a clean 15s dark electronic background score with transition whooshes."""
    rng = np.random.default_rng(2026)
    n = int(SAMPLE_RATE * duration)
    t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float64)
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    chords = [
        (0.0, 5.2, [110.0, 164.81, 196.0, 246.94]),
        (4.8, 10.2, [87.31, 130.81, 164.81, 220.0]),
        (9.8, 15.0, [130.81, 196.0, 246.94, 293.66]),
    ]
    for s, e, freqs in chords:
        mask = (t >= s) & (t < e)
        lt = t[mask] - s
        dur = e - s
        env = np.sin(np.minimum(lt / 0.5, 1.0) * np.minimum((dur - lt) / 0.6, 1.0) * math.pi / 2.0)
        for i, f in enumerate(freqs):
            det = 0.0035 * (1 if i % 2 == 0 else -1)
            wl = np.sin(2.0 * math.pi * f * (1 - det) * lt) + 0.18 * np.sin(4.0 * math.pi * f * lt)
            wr = np.sin(2.0 * math.pi * f * (1 + det) * lt) + 0.18 * np.sin(4.0 * math.pi * f * lt)
            left[mask] += wl * env * 0.075
            right[mask] += wr * env * 0.075

    # Soft pulse every 0.5s
    for bt in np.arange(0.5, duration - 0.5, 0.5):
        si = int(bt * SAMPLE_RATE)
        plen = int(0.28 * SAMPLE_RATE)
        ei = min(n, si + plen)
        pt = np.arange(ei - si) / SAMPLE_RATE
        f_inst = 46.0 + 68.0 * np.exp(-pt * 24.0)
        ph = 2.0 * math.pi * np.cumsum(f_inst) / SAMPLE_RATE
        sig = np.sin(ph) * np.exp(-pt * 10.0) * np.minimum(pt / 0.004, 1.0) * 0.16
        left[si:ei] += sig
        right[si:ei] += sig

    # Transition whooshes at 4.8s and 9.6s (aligned to xfade transitions)
    sos_bp = butter(4, [260, 2400], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    for wc in [5.1, 9.9]:
        si = max(0, int((wc - 0.35) * SAMPLE_RATE))
        ei = min(n, int((wc + 0.35) * SAMPLE_RATE))
        wlen = ei - si
        filt = sosfilt(sos_bp, rng.standard_normal(wlen))
        wt = np.linspace(0.0, 1.0, wlen)
        env = np.sin(wt * math.pi) ** 2.0
        left[si:ei] += filt * env * 0.14 * (1.0 - wt * 0.6)
        right[si:ei] += filt * env * 0.14 * (0.4 + wt * 0.6)

    sos_lp = butter(2, 5500, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    left = sosfilt(sos_lp, left)
    right = sosfilt(sos_lp, right)

    fi = int(0.25 * SAMPLE_RATE)
    fo = int(0.80 * SAMPLE_RATE)
    menv = np.ones(n)
    menv[:fi] = np.linspace(0.0, 1.0, fi)
    menv[-fo:] = np.linspace(1.0, 0.0, fo) ** 1.5
    left *= menv
    right *= menv

    peak = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1e-9)
    stereo = np.stack([left, right], axis=1) * (0.78 / peak)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def main() -> None:
    OUT_VIDEO.parent.mkdir(parents=True, exist_ok=True)
    TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)
    if not LUT_PATH.is_file():
        run([sys.executable, str(REPO_ROOT / "scripts" / "generate_phase2_lut.py")], "Generate 3D .cube LUT")

    with tempfile.TemporaryDirectory(prefix="saqib_p2_demo_") as td:
        work = Path(td)

        # 1. Render 3 animated motion-graphics source clips (6.0s each)
        renderer = ClipRenderer()
        raw_clips = []
        for cid in range(3):
            p = work / f"raw_{cid}.mp4"
            print(f"Rendering animated motion clip {cid + 1}/3 (6.0s)...")
            renderer.render_clip(cid, 6.0, p)
            raw_clips.append(p)

        # 2. Cut each clip precisely to 5.4s using kajisho5/ffmpeg-skill cut.py
        cut_clips = []
        for cid, rp in enumerate(raw_clips):
            cp = work / f"cut_{cid}.mp4"
            run(
                [
                    sys.executable, str(FFMPEG_SKILL / "cut.py"),
                    str(rp), "--start", "0.2", "--end", "5.6", "--accurate",
                    "-o", str(cp), "--overwrite", "--json-brief",
                ],
                f"Cut clip {cid + 1} (0.2s–5.6s) with ffmpeg-skill cut.py --accurate",
            )
            cut_clips.append(cp)

        # 3. Color grade each cut clip with custom 3D .cube LUT via ffmpeg-skill color.py
        graded_clips = []
        for cid, cp in enumerate(cut_clips):
            gp = work / f"graded_{cid}.mp4"
            run(
                [
                    sys.executable, str(FFMPEG_SKILL / "color.py"),
                    str(cp), "--lut", str(LUT_PATH),
                    "-o", str(gp), "--overwrite", "--json-brief",
                ],
                f"Apply 3D LUT grade to clip {cid + 1} via ffmpeg-skill color.py",
            )
            graded_clips.append(gp)

        # 4. Join 3 clips with two 0.6s xfade transitions (5.4 + 5.4 + 5.4 - 0.6 - 0.6 = 15.0s exact!)
        joined_video = work / "joined_15s.mp4"
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(graded_clips[0]),
                "-i", str(graded_clips[1]),
                "-i", str(graded_clips[2]),
                "-filter_complex",
                "[0:v][1:v]xfade=transition=slideleft:duration=0.6:offset=4.8[v01];"
                "[v01][2:v]xfade=transition=smoothup:duration=0.6:offset=9.6[vout]",
                "-map", "[vout]",
                "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
                str(joined_video),
            ],
            "Join clips with xfade slideleft + smoothup transitions (-> 15.0s)",
        )

        # 5. Synthesize real spoken narration (espeak-ng) + dark electronic music bed
        lines = [
            (0.45, "en-us", "145", "Welcome to Saqib AI Video Generation, phase two core engine."),
            (5.15, "en-us", "145", "We integrated Y T D L P, Whisper captions, and F F M P E G tools."),
            (10.15, "en-us", "145", "Ready for vertical reels, motion graphics, and phase three."),
        ]
        line_wavs = []
        for idx, (start_s, voice, spd, text) in enumerate(lines):
            lw = work / f"narr_{idx}.wav"
            run(["espeak-ng", "-v", voice, "-s", spd, "-p", "46", "-w", str(lw), text], f"Synthesize speech line {idx + 1}")
            line_wavs.append((start_s, lw))

        narration_wav = work / "phase2_demo_narration.wav"
        filter_parts = []
        inputs = []
        for idx, (start_s, lw) in enumerate(line_wavs):
            inputs.extend(["-i", str(lw)])
            delay_ms = int(start_s * 1000)
            filter_parts.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={delay_ms}|{delay_ms},volume=1.15[a{idx}]")
        mix_labels = "".join(f"[a{i}]" for i in range(len(line_wavs)))
        filter_parts.append(f"{mix_labels}amix=inputs={len(line_wavs)}:normalize=0,apad=whole_dur=15.0,atrim=0:15.0[narr]")
        run(
            ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(filter_parts), "-map", "[narr]", "-ar", "48000", "-ac", "2", str(narration_wav)],
            "Assemble 15.0s timed narration track",
        )

        # 6. Transcribe the actual narration locally using OpenAI Whisper -> SRT/VTT/JSON
        run(
            [
                sys.executable, str(REPO_ROOT / "scripts" / "transcribe_audio.py"),
                str(narration_wav),
                "--model", "base",
                "--language", "en",
                "--initial-prompt", "Saqib AI Video Generation, Phase 2, yt-dlp, Whisper, FFmpeg, Phase 3.",
                "--word-timestamps",
                "--out-dir", str(TRANSCRIPT_DIR),
            ],
            "Transcribe demo narration with OpenAI Whisper (CPU)",
        )
        srt_file = TRANSCRIPT_DIR / "phase2_demo_narration.srt"
        assert srt_file.is_file() and srt_file.stat().st_size > 20, "Whisper SRT missing or empty"

        # Generate background music bed and mix underneath narration (gentle bed level)
        music_wav = work / "music_15s.wav"
        synthesize_music_bed(music_wav, 15.0)
        mixed_wav = work / "mixed_raw.wav"
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(narration_wav), "-i", str(music_wav),
                "-filter_complex",
                "[0:a]highpass=f=90,lowpass=f=7600,volume=1.0[vox];"
                "[1:a]volume=0.28[bgm];"
                "[vox][bgm]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[mix]",
                "-map", "[mix]", "-ar", "48000", "-ac", "2", str(mixed_wav),
            ],
            "Mix narration with ducked dark electronic music bed",
        )

        # 7. Normalize mixed audio to -14 LUFS using kajisho5/ffmpeg-skill loudness.py
        norm_wav = work / "mixed_norm.wav"
        run(
            [
                sys.executable, str(FFMPEG_SKILL / "loudness.py"),
                str(mixed_wav), "-o", str(norm_wav), "-I", "-14", "--tp", "-1.0",
                "--overwrite", "--json-brief",
            ],
            "Normalize audio to -14 LUFS with ffmpeg-skill loudness.py",
        )

        # 8. Build crisp short-cue 1080x1920 ASS captions from Whisper word-level JSON
        json_file = TRANSCRIPT_DIR / "phase2_demo_narration.json"
        ass_file = TRANSCRIPT_DIR / "phase2_demo_narration.ass"
        wdata = json.loads(json_file.read_text(encoding="utf-8"))
        all_words = []
        for s in wdata.get("segments") or []:
            all_words.extend(s.get("words") or [])

        def fmt_ass_ts(sec: float) -> str:
            cs = max(0, int(round(sec * 100.0)))
            h, rem = divmod(cs, 360000)
            m, rem = divmod(rem, 6000)
            s_i, c_i = divmod(rem, 100)
            return f"{h}:{m:02d}:{s_i:02d}.{c_i:02d}"

        cues = []
        if all_words:
            chunk = []
            for w in all_words:
                chunk.append(w)
                if len(chunk) >= 5 or w["word"].rstrip().endswith((".", ",", "!")):
                    t0 = float(chunk[0]["start"])
                    t1 = max(t0 + 0.55, float(chunk[-1]["end"]) + 0.10)
                    txt = " ".join(x["word"].strip() for x in chunk).strip()
                    cues.append((t0, min(14.9, t1), txt))
                    chunk = []
            if chunk:
                t0 = float(chunk[0]["start"])
                t1 = max(t0 + 0.55, float(chunk[-1]["end"]) + 0.15)
                txt = " ".join(x["word"].strip() for x in chunk).strip()
                cues.append((t0, min(14.9, t1), txt))
        else:
            for s in wdata.get("segments") or []:
                cues.append((float(s["start"]), min(14.9, float(s["end"])), s["text"].strip()))

        ass_lines = [
            "[Script Info]",
            "Title: SAQIB Phase 2 Whisper Captions",
            "ScriptType: v4.00+",
            "PlayResX: 1080",
            "PlayResY: 1920",
            "ScaledBorderAndShadow: yes",
            "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: ReelCap,Inter,44,&H00FCFAF8,&H00F8BD38,&H00080D1A,&HB8080D1A,-1,0,0,0,100,100,1,0,3,16,0,2,88,88,210,1",
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        ]
        for t0, t1, txt in cues:
            safe_txt = txt.replace("{", "(").replace("}", ")")
            ass_lines.append(f"Dialogue: 0,{fmt_ass_ts(t0)},{fmt_ass_ts(t1)},ReelCap,,0,0,0,,{safe_txt}")
        ass_file.write_text("\n".join(ass_lines) + "\n", encoding="utf-8")

        sub_escaped = str(ass_file).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(joined_video),
                "-i", str(norm_wav),
                "-vf", f"ass='{sub_escaped}'",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-profile:v", "high", "-level", "4.2",
                "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-movflags", "+faststart",
                "-t", "15.0",
                str(OUT_VIDEO),
            ],
            "Burn Whisper ASS captions (1080x1920 safe zone) and export final 15s vertical MP4",
        )

    size_mb = OUT_VIDEO.stat().st_size / (1024 * 1024)
    print(f"COMPLETE: {OUT_VIDEO} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
