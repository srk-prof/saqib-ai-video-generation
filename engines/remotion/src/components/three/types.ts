/**
 * SAQIB AI VIDEO GENERATION 1.0 — Phase 6 Three.js & 3D Scene Foundation Types
 * Prepared for CPU-compatible @remotion/three rendering AND future Phase 8 presenter masking.
 */

export type CameraMode = 'perspective' | 'orthographic';
export type LightingPresetName = 'dark-cinema' | 'cyan-indigo' | 'studio-soft';
export type MaterialStyleName = 'matte' | 'metallic' | 'glass' | 'emissive' | 'transparent';
export type PresenterPlacement = 'left' | 'center' | 'right';

export interface CameraKeyframe {
  frame: number;
  position: [number, number, number];
  target: [number, number, number];
  fov?: number;
}

export interface ThreeDPresenterSlotConfig {
  placement: PresenterPlacement;
  videoSrc?: string;
  alphaMaskSrc?: string; // Future Phase 8 segmentation matte video
  depthZ?: number;
  scale?: number;
}

export interface SocialIconCardSpec {
  id: string;
  label: string;
  accent: string;
  position: [number, number, number];
}
