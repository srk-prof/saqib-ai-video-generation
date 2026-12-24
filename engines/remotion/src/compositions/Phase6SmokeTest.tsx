import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {
  AudioWaveform3D,
  CurvedCardCarousel3D,
  DeterministicCameraRig,
  FloatingMediaCard3D,
  LightingRig,
  Smartphone3D,
  Tablet3D,
} from '../components/three';

const CAROUSEL = [
  {id: 'a', title: 'THREE.JS', accent: '#38BDF8'},
  {id: 'b', title: 'R3F V9', accent: '#6366F1'},
  {id: 'c', title: 'DREI V10', accent: '#A855F7'},
  {id: 'd', title: 'REMOTION', accent: '#34D399'},
];

const HeroEmblem: React.FC = () => {
  const frame = useCurrentFrame();
  const rotY = interpolate(frame, [0, 75], [0, Math.PI * 1.4]);
  const rotX = interpolate(frame, [0, 75], [0.2, 0.75]);

  return (
    <mesh position={[0, 1.35, 0.2]} rotation={[rotX, rotY, 0]} castShadow>
      <torusKnotGeometry args={[0.42, 0.13, 64, 12]} />
      <meshPhysicalMaterial
        color="#38BDF8"
        emissive="#6366F1"
        emissiveIntensity={0.28}
        metalness={0.85}
        roughness={0.18}
        clearcoat={1.0}
        clearcoatRoughness={0.15}
      />
    </mesh>
  );
};

export const Phase6SmokeTest: React.FC = () => {
  const {width, height} = useVideoConfig();

  return (
    <AbsoluteFill style={{backgroundColor: '#060810'}}>
      <ThreeCanvas
        width={width}
        height={height}
        camera={{fov: 45, position: [0, 0.8, 6.4], near: 0.1, far: 100}}
        shadows
        gl={{antialias: true, alpha: false, powerPreference: 'default'}}
      >
        <color attach="background" args={['#060810']} />
        <fog attach="fog" args={['#060810', 8, 22]} />
        <DeterministicCameraRig mode="orbit" orbitRadius={6.2} orbitStartAngle={-0.32} orbitEndAngle={0.42} />
        <LightingRig preset="cyan-indigo" enableShadowMap showFloor />
        <HeroEmblem />
        <CurvedCardCarousel3D items={CAROUSEL} radius={2.5} y={0.15} />
        <FloatingMediaCard3D title="SAQIB 3D" subtitle="WEBGL2 CPU" accent="#38BDF8" position={[0, 2.55, -0.4]} size={[2.4, 0.95]} />
        <Smartphone3D position={[-1.45, -0.35, 1.35]} label="9:16" accent="#38BDF8" />
        <Tablet3D position={[1.45, -0.35, 1.15]} label="3D UI" accent="#A855F7" />
        <AudioWaveform3D bars={13} position={[0, -1.65, 1.6]} width={3.0} maxHeight={0.65} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
