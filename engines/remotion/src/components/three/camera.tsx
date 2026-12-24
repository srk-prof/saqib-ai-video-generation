import React, {useEffect} from 'react';
import {useThree} from '@react-three/fiber';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import * as THREE from 'three';
import {MOTION_BEZIER} from '../spatial/timing';

export interface DeterministicCameraRigProps {
  orbitRadius?: number;
  orbitStartAngle?: number;
  orbitEndAngle?: number;
  heightStart?: number;
  heightEnd?: number;
  dollyZStart?: number;
  dollyZEnd?: number;
  target?: [number, number, number];
  mode?: 'orbit' | 'dolly' | 'static';
}

/**
 * Deterministic frame-accurate camera rig for @remotion/three.
 * Avoids uncontrolled real-time useFrame delta loops so rendering any frame
 * repeatedly produces identical output.
 */
export const DeterministicCameraRig: React.FC<DeterministicCameraRigProps> = ({
  orbitRadius = 6.2,
  orbitStartAngle = -0.35,
  orbitEndAngle = 0.45,
  heightStart = 1.1,
  heightEnd = 0.45,
  dollyZStart = 6.8,
  dollyZEnd = 5.4,
  target = [0, 0, 0],
  mode = 'orbit',
}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const {camera} = useThree();

  const p = MOTION_BEZIER.smooth(frame / Math.max(1, durationInFrames - 1));

  useEffect(() => {
    if (mode === 'orbit') {
      const angle = interpolate(p, [0, 1], [orbitStartAngle, orbitEndAngle]);
      const y = interpolate(p, [0, 1], [heightStart, heightEnd]);
      const r = interpolate(p, [0, 1], [orbitRadius + 0.5, orbitRadius - 0.3]);
      camera.position.set(Math.sin(angle) * r, y, Math.cos(angle) * r);
    } else if (mode === 'dolly') {
      const z = interpolate(p, [0, 1], [dollyZStart, dollyZEnd]);
      const y = interpolate(p, [0, 1], [heightStart, heightEnd]);
      camera.position.set(0, y, z);
    } else {
      camera.position.set(0, heightStart, dollyZStart);
    }
    camera.lookAt(new THREE.Vector3(target[0], target[1], target[2]));
    camera.updateProjectionMatrix();
  }, [camera, mode, p, orbitRadius, orbitStartAngle, orbitEndAngle, heightStart, heightEnd, dollyZStart, dollyZEnd, target]);

  return null;
};
