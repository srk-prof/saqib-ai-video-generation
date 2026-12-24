#!/usr/bin/env python3
"""
Generate SAQIB AI VIDEO GENERATION's reusable 3D .cube LUT:
templates/luts/saqib_dark_cinema.cube

A subtle, crisp dark-cinema look:
- Gently deepened obsidian shadows with cool cyan/indigo tint
- Clean neutral-crisp midtones with slight S-curve contrast
- Controlled luminous highlights without clipping skin tones
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
LUT_PATH = REPO_ROOT / "templates" / "luts" / "saqib_dark_cinema.cube"
SIZE = 33


def s_curve(x: np.ndarray, strength: float = 0.22) -> np.ndarray:
    return np.clip(x + strength * (x - 0.5) * (1.0 - np.abs(2.0 * x - 1.0)) * 2.0, 0.0, 1.0)


def main() -> None:
    LUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    vals = np.linspace(0.0, 1.0, SIZE, dtype=np.float64)

    lines = [
        'TITLE "SAQIB Dark Cinema v1.0"',
        f"LUT_3D_SIZE {SIZE}",
        "DOMAIN_MIN 0.0 0.0 0.0",
        "DOMAIN_MAX 1.0 1.0 1.0",
        "",
    ]

    # .cube order: R varies fastest, then G, then B
    b_grid, g_grid, r_grid = np.meshgrid(vals, vals, vals, indexing="ij")
    r = r_grid.ravel()
    g = g_grid.ravel()
    b = b_grid.ravel()

    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    shadow_w = np.clip(1.0 - luma * 1.9, 0.0, 1.0) ** 1.4
    high_w = np.clip((luma - 0.48) * 1.9, 0.0, 1.0) ** 1.3

    # Subtle contrast curve
    rc = s_curve(r, 0.20)
    gc = s_curve(g, 0.18)
    bc = s_curve(b, 0.20)

    # Cool shadow push (teal/indigo slate) & subtle clean highlight polish
    ro = rc - 0.025 * shadow_w + 0.022 * high_w
    go = gc + 0.008 * shadow_w + 0.014 * high_w
    bo = bc + 0.045 * shadow_w + 0.028 * high_w

    # Mild saturation boost (1.08x) around luma
    lum_o = 0.2126 * ro + 0.7152 * go + 0.0722 * bo
    ro = np.clip(lum_o + (ro - lum_o) * 1.08, 0.0, 1.0)
    go = np.clip(lum_o + (go - lum_o) * 1.08, 0.0, 1.0)
    bo = np.clip(lum_o + (bo - lum_o) * 1.08, 0.0, 1.0)

    for rv, gv, bv in zip(ro, go, bo):
        lines.append(f"{rv:.6f} {gv:.6f} {bv:.6f}")

    LUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote 3D LUT ({SIZE}^3 = {SIZE**3} entries): {LUT_PATH}")


if __name__ == "__main__":
    main()
