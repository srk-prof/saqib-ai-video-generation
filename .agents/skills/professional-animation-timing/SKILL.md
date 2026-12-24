---
name: professional-animation-timing
description: Deterministic spring presets, cubic-Bezier easing curves, stagger scheduling, and lightweight CPU velocity motion blur using timing.ts, Remotion spring(), and GSAP 3.15.1.
---

# Professional Animation Timing

Backed by verified modules:
- [`engines/remotion/src/components/spatial/timing.ts`](../../../engines/remotion/src/components/spatial/timing.ts):
  - `MOTION_BEZIER`: `snappy`, `smooth`, `editorial`, `overshoot`, `linear`
  - `SPRING_PRESETS`: `crisp`, `soft`, `bouncy`, `heavy`
  - `staggeredSpring(frame, fps, index, staggerFrames, delayFrames, preset)`
  - `velocityBlurPx(delta, factor, maxPx)` (CPU-friendly CSS filter approximation)
- Installed GSAP `3.15.1` in both `engines/remotion/` and `engines/hyperframes/`
- Reference principles: [`animation-principles`](../animation-principles/SKILL.md)
