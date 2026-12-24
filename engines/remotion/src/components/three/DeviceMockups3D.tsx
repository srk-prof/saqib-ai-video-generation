import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {useCanvasLabelTexture} from './textures';

export interface Smartphone3DProps {
  position?: [number, number, number];
  label?: string;
  accent?: string;
}

export const Smartphone3D: React.FC<Smartphone3DProps> = ({
  position = [-1.75, -0.1, 1.0],
  label = '9:16',
  accent = '#38BDF8',
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 16, stiffness: 120}});
  const screenTex = useCanvasLabelTexture({text: label, subtitle: 'REEL 3D', accent, width: 256, height: 512});

  return (
    <group
      position={[position[0], position[1] + Math.sin(frame * 0.1) * 0.08, position[2]]}
      rotation={[0.08, interpolate(frame, [0, 75], [-0.45, 0.25]), 0]}
      scale={0.75 + 0.25 * s}
    >
      <mesh castShadow>
        <boxGeometry args={[0.92, 1.84, 0.09]} />
        <meshStandardMaterial color="#1E293B" metalness={0.8} roughness={0.22} />
      </mesh>
      <mesh position={[0, 0, 0.048]}>
        <planeGeometry args={[0.82, 1.7]} />
        <meshStandardMaterial map={screenTex} emissive={accent} emissiveIntensity={0.14} roughness={0.2} />
      </mesh>
    </group>
  );
};

export interface Laptop3DProps {
  position?: [number, number, number];
  label?: string;
  accent?: string;
}

export const Laptop3D: React.FC<Laptop3DProps> = ({
  position = [0, -0.6, 0],
  label = 'STUDIO',
  accent = '#6366F1',
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const open = spring({frame, fps, config: {damping: 18, stiffness: 100}});
  const tex = useCanvasLabelTexture({text: label, subtitle: 'TIMELINE', accent, width: 512, height: 320});

  return (
    <group position={position}>
      {/* Base */}
      <mesh castShadow receiveShadow>
        <boxGeometry args={[2.1, 0.08, 1.35]} />
        <meshStandardMaterial color="#334155" metalness={0.75} roughness={0.3} />
      </mesh>
      {/* Hinged lid */}
      <group position={[0, 0.04, -0.66]} rotation={[interpolate(open, [0, 1], [-1.5, -0.18]), 0, 0]}>
        <mesh position={[0, 0.66, 0]} castShadow>
          <boxGeometry args={[2.1, 1.32, 0.06]} />
          <meshStandardMaterial color="#1E293B" metalness={0.8} roughness={0.25} />
        </mesh>
        <mesh position={[0, 0.66, 0.034]}>
          <planeGeometry args={[1.94, 1.18]} />
          <meshStandardMaterial map={tex} emissive={accent} emissiveIntensity={0.12} />
        </mesh>
      </group>
    </group>
  );
};

export interface Tablet3DProps {
  position?: [number, number, number];
  label?: string;
  accent?: string;
}

export const Tablet3D: React.FC<Tablet3DProps> = ({
  position = [1.75, 0, 0.9],
  label = 'PREVIEW',
  accent = '#A855F7',
}) => {
  const frame = useCurrentFrame();
  const tex = useCanvasLabelTexture({text: label, subtitle: '3D UI', accent, width: 384, height: 512});

  return (
    <group
      position={[position[0], position[1] + Math.cos(frame * 0.09) * 0.07, position[2]]}
      rotation={[0, interpolate(frame, [0, 75], [0.42, -0.22]), 0]}
    >
      <mesh castShadow>
        <boxGeometry args={[1.15, 1.52, 0.07]} />
        <meshStandardMaterial color="#1E293B" metalness={0.75} roughness={0.22} />
      </mesh>
      <mesh position={[0, 0, 0.038]}>
        <planeGeometry args={[1.05, 1.4]} />
        <meshStandardMaterial map={tex} emissive={accent} emissiveIntensity={0.1} />
      </mesh>
    </group>
  );
};
