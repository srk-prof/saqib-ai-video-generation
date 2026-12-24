import {Easing, spring} from 'remotion';
import type {MotionCurveName, SpeechWordCue} from './types';

export const MOTION_BEZIER: Record<MotionCurveName, (t: number) => number> = {
  snappy: Easing.bezier(0.22, 1, 0.36, 1),
  smooth: Easing.bezier(0.4, 0, 0.2, 1),
  editorial: Easing.bezier(0.16, 1, 0.3, 1),
  overshoot: Easing.bezier(0.34, 1.56, 0.64, 1),
  linear: Easing.linear,
};

export const SPRING_PRESETS = {
  crisp: {damping: 18, stiffness: 180, mass: 0.9},
  soft: {damping: 22, stiffness: 110, mass: 1.0},
  bouncy: {damping: 12, stiffness: 170, mass: 0.85},
  heavy: {damping: 26, stiffness: 90, mass: 1.2},
} as const;

export function staggeredSpring(
  frame: number,
  fps: number,
  index: number,
  staggerFrames = 4,
  delayFrames = 0,
  preset: keyof typeof SPRING_PRESETS = 'crisp',
): number {
  return spring({
    frame: frame - delayFrames - index * staggerFrames,
    fps,
    config: SPRING_PRESETS[preset],
  });
}

/**
 * Lightweight CSS filter blur approximation driven by instantaneous speed
 * (CPU-friendly alternative to multi-pass shader motion blur).
 */
export function velocityBlurPx(delta: number, factor = 0.22, maxPx = 6): number {
  const px = Math.abs(delta) * factor;
  return px < 0.25 ? 0 : Math.min(maxPx, Number(px.toFixed(2)));
}

export function activeWordIndex(cues: SpeechWordCue[], currentMs: number): number {
  for (let i = 0; i < cues.length; i++) {
    if (currentMs >= cues[i].startMs && currentMs < cues[i].endMs) {
      return i;
    }
  }
  return -1;
}
