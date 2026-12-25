---
name: saqib-master-video-director
description: Primary top-level orchestrator for SAQIB AI VIDEO GENERATION 1.0. Understands natural-language video requests in English, Hindi, and Hinglish, selects among 9 production modes and verified local CPU engines without activating unnecessary skills, manages editable project JSON & scene checkpoints, enforces hardware/GPU-blocked honesty, and runs final FFprobe/QC validation.
---

# SAQIB Master Video Director

Top-level natural-language orchestrator for **SAQIB AI VIDEO GENERATION 1.0**. Unifies Phases 1–8 without duplicating specialized skills.

## 11-Step Decision Pipeline

1. **Understand creative objective** (audience, tone, language: English / Hindi / Hinglish, custom style — never lock to one template).
2. **Identify video category / mode** (`MODE_01`–`MODE_09` via [`workflows/production_modes.json`](../../../workflows/production_modes.json)).
3. **Inspect available input assets** (`assets/`, project folder, duration, audio presence, resolution).
4. **Determine required editing techniques** (deterministic executable rules vs. agent creative choices).
5. **Select suitable verified engines & skills** via [`scripts/master_director.py`](../../../scripts/master_director.py) — **never** activate every skill at once; exclude `BLOCKED` / `GPU EXECUTION BLOCKED` engines.
6. **Create / load structured project JSON** conforming to [`templates/project-schema.json`](../../../templates/project-schema.json).
7. **Execute required processing & animation workflows** (preserving intermediate alpha/tracking/timeline files for single-scene revisions).
8. **Render preview first** (`540×960`, `--gl=swangle --concurrency=1` for 3D) when iterating or requested.
9. **Run automated final QC** via [`scripts/final_qc.py`](../../../scripts/final_qc.py) (distinguish measured metrics from subjective visual review).
10. **Export final deliverable** (default: `1080×1920`, `9:16`, `30 fps` CFR, `H.264/yuv420p/+faststart`, `AAC 48 kHz` stereo, or custom spec if asked).
11. **Report actual execution results & limitations** honestly with FFprobe evidence.

## Executable Master Commands

```bash
# Route a natural-language request (English, Hindi, or Hinglish)
python3 scripts/master_director.py route --request "Create a 3D motion graphics talking-head reel"

# Initialize a reusable editable project JSON
python3 scripts/master_director.py init --name my_first_reel --mode MODE_02_SPATIAL_3D_TALKING_HEAD --objective "AI education reel"

# Mark only scene 3 for revision (keeps scenes 1–2 checkpointed!)
python3 scripts/master_director.py revise-scene --project projects/my_first_reel/project.json --scene scene_03 --note "Tighter framing and pop SFX"

# Show live hardware-checked capabilities & blocked engines
python3 scripts/master_director.py capabilities

# Run unified final QC on an exported MP4
python3 scripts/final_qc.py --video exports/smoke_phase8_spatial_3s_540x960_30fps.mp4 --width 540 --height 960
```

## Non-Negotiable Rules

- Never present natural-language prompts as native platform slash commands.
- Never silently substitute a photo slideshow for failed animation, or keyframe animation for `MODE_09` generative MotionClone inference.
- Never auto-select `mattypark/Motion-graphics-skill` (`BLOCKED`) or `LPengYang/MotionClone` (`GPU EXECUTION BLOCKED`).
- Never use paid APIs without explicit user approval.
- Keep creative direction (hook, palette, typography, pacing, CTA, camera vibe) flexible per video and separate from deterministic execution scripts.
