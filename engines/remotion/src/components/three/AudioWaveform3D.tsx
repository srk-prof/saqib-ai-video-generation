import React from 'react';
import {useCurrentFrame} from 'remotion';
import type {ThreeDPresenterSlotConfig} from './types';

export interface AudioWaveform3DProps {
  bars?: number;
  position?: [number, number, number];
  width?: number;
  maxHeight?: number;
  energySeries?: number[];
}

export const AudioWaveform3D: React.FC<AudioWaveform3DProps> = ({
  bars = 15,
  position = [0, -1.55, 1.15],
  width = 3.4,
  maxHeight = 0.72,
  energySeries,
}) => {
  const frame = useCurrentFrame();
  const energy =
    energySeries && energySeries.length > 0
      ? energySeries[Math.min(energySeries.length - 1, frame)]
      : 0.85;
  const step = width / Math.max(1, bars - 1);

  return (
    <group position={position}>
      {Array.from({length: bars}).map((_, i) => {
        const env = 0.3 + 0.7 * Math.sin((i / Math.max(1, bars - 1)) * Math.PI);
        const h = Math.max(0.12, maxHeight * env * energy * (0.4 + 0.6 * Math.abs(Math.sin(frame * 0.28 + i * 0.52))));
        const color = i % 2 === 0 ? '#38BDF8' : '#818CF8';
        return (
          <mesh key={i} position={[-width / 2 + i * step, h / 2, 0]} castShadow>
            <boxGeometry args={[0.12, h, 0.12]} />
            <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.35} metalness={0.4} roughness={0.25} />
          </mesh>
        );
      })}
    </group>
  );
};

/**
 * Occlusion-ready placeholder plane for future Phase 8 presenter segmentation / alpha masking.
 * No segmentation models are installed in Phase 6.
 */
export const PresenterSlot3D: React.FC<{config: ThreeDPresenterSlotConfig}> = ({config}) => {
  const x = config.placement === 'left' ? -1.4 : config.placement === 'right' ? 1.4 : 0;
  const z = config.depthZ ?? 0.5;
  const scale = config.scale ?? 1.0;

  return (
    <mesh position={[x, -0.35, z]} scale={scale}>
      <planeGeometry args={[1.5, 2.4]} />
      <meshStandardMaterial
        color="#1E293B"
        transparent
        opacity={0.22}
        roughness={0.5}
      />
    </mesh>
  );
};
