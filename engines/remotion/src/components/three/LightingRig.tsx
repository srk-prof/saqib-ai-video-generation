import React from 'react';
import type {LightingPresetName} from './types';

export interface LightingRigProps {
  preset?: LightingPresetName;
  enableShadowMap?: boolean;
  showFloor?: boolean;
}

/**
 * Lightweight CPU-friendly Three.js lighting rig with optional soft shadow floor.
 */
export const LightingRig: React.FC<LightingRigProps> = ({
  preset = 'dark-cinema',
  enableShadowMap = true,
  showFloor = true,
}) => {
  const palette =
    preset === 'cyan-indigo'
      ? {key: '#38BDF8', rim: '#6366F1', fill: '#A855F7', amb: 0.75}
      : preset === 'studio-soft'
        ? {key: '#F8FAFC', rim: '#38BDF8', fill: '#CBD5E1', amb: 0.95}
        : {key: '#E0F2FE', rim: '#6366F1', fill: '#38BDF8', amb: 0.65};

  return (
    <>
      <ambientLight intensity={palette.amb} />
      <hemisphereLight args={[palette.key, '#0B1020', 0.8]} />
      <directionalLight
        position={[4.5, 6.5, 5.0]}
        intensity={2.4}
        color={palette.key}
        castShadow={enableShadowMap}
        shadow-mapSize={[512, 512]}
        shadow-camera-near={1}
        shadow-camera-far={20}
      />
      <directionalLight position={[-5.0, 2.5, -3.5]} intensity={1.6} color={palette.rim} />
      <pointLight position={[0, 1.8, 3.2]} intensity={1.2} distance={10} color={palette.fill} />
      {showFloor ? (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -2.15, 0]} receiveShadow>
          <planeGeometry args={[28, 28]} />
          <meshStandardMaterial color="#070A12" roughness={0.62} metalness={0.35} />
        </mesh>
      ) : null}
    </>
  );
};
