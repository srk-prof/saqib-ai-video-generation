---
name: motion-graphics-quality-control
description: Automated technical and visual QC for motion graphics renders using FFprobe specs, pixel motion-delta checks, ffmpeg-skill check.py/look.py, and frame inspection.
---

# Motion Graphics Quality Control

Backed by verified local QC tools:
- FFprobe spec & motion checks: [`tests/verify_phase1_video.py`](../../../tests/verify_phase1_video.py), [`tests/verify_phase3_engines.py`](../../../tests/verify_phase3_engines.py), [`tests/verify_phase5_motion.py`](../../../tests/verify_phase5_motion.py)
- Platform compliance: `.agents/skills/ffmpeg-skill/scripts/check.py <video> --platform reels|shorts`
- Contact-sheet extraction: `.agents/skills/ffmpeg-skill/scripts/look.py <video> --tiles 3x2 -o sheet.png`
- Checklist: `1080×1920`, `9:16`, `30 FPS` CFR, `H.264`, `yuv420p` (note intermediate `yuvj420p` if JPEG-framed), `AAC 48 kHz` stereo when audio present, `-14 LUFS`, genuine inter-frame motion delta, and visual inspection confirming zero overlap/clipping/missing glyphs.
