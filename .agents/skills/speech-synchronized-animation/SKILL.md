---
name: speech-synchronized-animation
description: Connects Whisper word timestamps and speech_to_graphics.py highlighted_words directly to deterministic Remotion spring/interpolate timings (timing.ts) and 3D waveform animation.
---

# Speech-Synchronized Animation

Pairs [`speech_to_graphics.py`](../../../engines/spatial_talking_head/speech_to_graphics.py) (`highlighted_words`, scene `start_time`/`end_time`) with:
- Phase 5 Remotion spring/Bezier helpers (`engines/remotion/src/components/spatial/timing.ts`, `KineticKeyword.tsx`, `AudioWaveform.tsx`).
- Phase 6 3D audio-driven visuals (`AudioWaveform3D.tsx`).
- Existing Phase 5 [`speech-synchronized-motion`](../speech-synchronized-motion/SKILL.md) skill (reuse; do not duplicate).
