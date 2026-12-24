/**
 * SAQIB AI VIDEO GENERATION 1.0 — Spatial Talking Head Motion Foundation
 * Typed interfaces for current 2.5D motion components AND future phases:
 * - Presenter segmentation & alpha masking (Phase 7+)
 * - Body / face / cursor tracking streams
 * - Three.js / WebGL 3D layer mounting (Phase 6+)
 */

export type MotionCurveName =
  | 'snappy'
  | 'smooth'
  | 'editorial'
  | 'overshoot'
  | 'linear';

export interface SpatialTransform3D {
  x?: number;
  y?: number;
  z?: number;
  rotateX?: number;
  rotateY?: number;
  rotateZ?: number;
  scale?: number;
  perspective?: number;
}

export interface SpeechWordCue {
  word: string;
  startMs: number;
  endMs: number;
}

export interface SoundCue {
  id: string;
  category: 'whoosh' | 'pop' | 'click' | 'riser' | 'impact' | 'tick' | 'ding';
  atSeconds: number;
  gainDb?: number;
  file?: string;
}

/**
 * Future interface: presenter segmentation matte / alpha video stream.
 * Heavyweight segmentation models are intentionally NOT installed in Phase 5.
 */
export interface PresenterMaskLayer {
  videoSrc: string;
  matteSrc?: string;
  featherPx?: number;
  side: 'left' | 'right' | 'center' | 'bottom-pip';
  scale?: number;
  offsetX?: number;
  offsetY?: number;
}

/**
 * Future interface: frame-indexed face / hand / body anchor coordinate.
 */
export interface BodyTrackPoint {
  frame: number;
  x: number; // normalized 0..1
  y: number; // normalized 0..1
  confidence: number;
}

/**
 * Future interface: external 3D scene slot (Three.js / R3F in Phase 6+).
 */
export interface ThreeDLayerSlot {
  sceneId: string;
  cameraFov?: number;
  enableShadows?: boolean;
  transparent?: boolean;
}
