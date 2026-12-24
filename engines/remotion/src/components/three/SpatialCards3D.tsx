import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {MOTION_BEZIER} from '../spatial/timing';
import {useCanvasLabelTexture} from './textures';

export interface FloatingMediaCard3DProps {
  title: string;
  subtitle?: string;
  accent?: string;
  position?: [number, number, number];
  size?: [number, number];
  tiltY?: number;
}

export const FloatingMediaCard3D: React.FC<FloatingMediaCard3DProps> = ({
  title,
  subtitle,
  accent = '#38BDF8',
  position = [0, 0, 0],
  size = [2.2, 1.25],
  tiltY = 0,
}) => {
  const frame = useCurrentFrame();
  const tex = useCanvasLabelTexture({text: title, subtitle, accent});
  const floatY = Math.sin(frame * 0.09 + position[0]) * 0.09;

  return (
    <group position={[position[0], position[1] + floatY, position[2]]} rotation={[0, tiltY, 0]}>
      <mesh castShadow receiveShadow>
        <boxGeometry args={[size[0], size[1], 0.08]} />
        <meshStandardMaterial color="#0F172A" metalness={0.55} roughness={0.28} />
      </mesh>
      <mesh position={[0, 0, 0.045]}>
        <planeGeometry args={[size[0] * 0.96, size[1] * 0.94]} />
        <meshStandardMaterial map={tex} emissive="#0EA5E9" emissiveIntensity={0.08} roughness={0.35} />
      </mesh>
    </group>
  );
};

export interface CurvedCarouselItem {
  id: string;
  title: string;
  accent: string;
}

export interface CurvedCardCarousel3DProps {
  items: CurvedCarouselItem[];
  radius?: number;
  y?: number;
}

export const CurvedCardCarousel3D: React.FC<CurvedCardCarousel3DProps> = ({
  items,
  radius = 2.9,
  y = 0.2,
}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const spin = MOTION_BEZIER.smooth(frame / Math.max(1, durationInFrames - 1)) * Math.PI * 1.1;

  return (
    <group position={[0, y, -0.6]} rotation={[0, spin, 0]}>
      {items.map((item, idx) => {
        const theta = (idx / Math.max(1, items.length)) * Math.PI * 2;
        return (
          <FloatingMediaCard3D
            key={item.id}
            title={item.title}
            accent={item.accent}
            position={[Math.sin(theta) * radius, 0, Math.cos(theta) * radius]}
            size={[1.6, 0.92]}
            tiltY={theta}
          />
        );
      })}
    </group>
  );
};
