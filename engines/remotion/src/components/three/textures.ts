import {useEffect, useMemo} from 'react';
import * as THREE from 'three';

export interface LabelTextureOptions {
  text: string;
  subtitle?: string;
  accent?: string;
  bg?: string;
  width?: number;
  height?: number;
}

/**
 * Generates an offline deterministic CanvasTexture for crisp 3D labels,
 * floating cards, and UI panels without remote font CDN dependencies.
 */
export function useCanvasLabelTexture({
  text,
  subtitle,
  accent = '#38BDF8',
  bg = '#0B1224',
  width = 512,
  height = 256,
}: LabelTextureOptions): THREE.CanvasTexture {
  const texture = useMemo(() => {
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext('2d');
    if (ctx) {
      ctx.fillStyle = bg;
      ctx.fillRect(0, 0, width, height);

      // Border frame
      ctx.strokeStyle = accent;
      ctx.lineWidth = 6;
      ctx.strokeRect(8, 8, width - 16, height - 16);

      // Accent top bar
      ctx.fillStyle = accent;
      ctx.fillRect(28, 28, 72, 10);

      // Main text
      ctx.fillStyle = '#F8FAFC';
      ctx.font = `900 ${Math.round(height * 0.22)}px Inter, Roboto, DejaVu Sans, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, width / 2, subtitle ? height * 0.50 : height * 0.56);

      if (subtitle) {
        ctx.fillStyle = '#94A3B8';
        ctx.font = `600 ${Math.round(height * 0.11)}px Inter, Roboto, DejaVu Sans, sans-serif`;
        ctx.fillText(subtitle, width / 2, height * 0.74);
      }
    }
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.needsUpdate = true;
    return tex;
  }, [text, subtitle, accent, bg, width, height]);

  useEffect(() => {
    return () => {
      texture.dispose();
    };
  }, [texture]);

  return texture;
}

/**
 * Safe VideoTexture wrapper helper with SRGB color space and cleanup.
 * For deterministic offline Remotion video textures, prefer @remotion/three's
 * useVideoTexture() or canvas-decoded frames.
 */
export function configureVideoTexture(videoEl: HTMLVideoElement): THREE.VideoTexture {
  const tex = new THREE.VideoTexture(videoEl);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  return tex;
}
