import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {AbsoluteFill, Img, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {
  AudioWaveform3D,
  CurvedCardCarousel3D,
  DeterministicCameraRig,
  FloatingMediaCard3D,
  LightingRig,
  Smartphone3D,
} from '../components/three';

export interface Phase8SpatialProps {
  presenterSrc?: string;
  headline?: string;
  eyebrow?: string;
  accentColor?: string;
  secondaryAccent?: string;
  bgPrimary?: string;
  bgSecondary?: string;
  presenterLayout?: 'left' | 'center' | 'right';
}

const DEFAULT_CARDS = [
  {id: 'seg', title: 'MASKING', accent: '#38BDF8'},
  {id: 'trk', title: 'TRACKING', accent: '#6366F1'},
  {id: 'occ', title: 'OCCLUSION', accent: '#A855F7'},
  {id: 'sfx', title: 'SPATIAL SFX', accent: '#34D399'},
];

/**
 * Reusable 9-Layer Parameterized Spatial Talking Head Composition (Phase 8).
 * Places presenter RGBA cutout (L05) BETWEEN background typography/3D (L01-L04)
 * and foreground 3D objects, badges, and captions (L06-L09).
 */
export const Phase8SpatialTalkingHead: React.FC<Phase8SpatialProps> = ({
  presenterSrc,
  headline = 'SPATIAL AI',
  eyebrow = '9-LAYER ENGINE',
  accentColor = '#38BDF8',
  secondaryAccent = '#6366F1',
  bgPrimary = '#060A14',
  bgSecondary = '#101D38',
  presenterLayout = 'center',
}) => {
  const frame = useCurrentFrame();
  const {fps, width, height, durationInFrames} = useVideoConfig();

  const enter = spring({frame, fps, config: {damping: 16, stiffness: 110}});
  const headDriftX = interpolate(frame, [0, durationInFrames], [-22, 22]);
  const presenterScale = interpolate(frame, [0, durationInFrames], [0.98, 1.04]);
  const ctaPop = spring({frame: Math.max(0, frame - 18), fps, config: {damping: 14, stiffness: 140}});
  const cursorX = interpolate(frame, [10, 60], [width * 0.62, width * 0.34], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cursorY = interpolate(frame, [10, 60], [height * 0.72, height * 0.66], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const presenterLeft =
    presenterLayout === 'left' ? '-10%' : presenterLayout === 'right' ? '10%' : '0%';

  return (
    <AbsoluteFill style={{backgroundColor: bgPrimary, overflow: 'hidden', fontFamily: 'Inter, system-ui, sans-serif'}}>
      {/* L01 + L02: Studio background & radial environmental depth */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 38%, ${bgSecondary} 0%, ${bgPrimary} 72%)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: '36%',
          width: width * 0.9,
          height: width * 0.9,
          transform: 'translate(-50%, -50%)',
          borderRadius: '999px',
          background: `radial-gradient(circle, ${accentColor}33 0%, transparent 65%)`,
          filter: 'blur(28px)',
        }}
      />

      {/* L03: Background kinetic typography BEHIND presenter */}
      <div
        style={{
          position: 'absolute',
          top: height * 0.14,
          left: 0,
          right: 0,
          textAlign: 'center',
          transform: `translateX(${headDriftX}px) scale(${0.92 + enter * 0.08})`,
          opacity: enter * 0.92,
        }}
      >
        <div
          style={{
            fontSize: Math.round(width * 0.036),
            letterSpacing: '0.28em',
            color: accentColor,
            fontWeight: 700,
            marginBottom: 8,
          }}
        >
          {eyebrow}
        </div>
        <div
          style={{
            fontSize: Math.round(width * 0.19),
            lineHeight: 0.9,
            fontWeight: 900,
            letterSpacing: '-0.04em',
            color: '#F8FAFC',
            textShadow: `0 12px 48px ${secondaryAccent}66`,
          }}
        >
          {headline}
        </div>
      </div>

      {/* L04: Background 3D carousel BEHIND presenter (transparent WebGL2 canvas) */}
      <ThreeCanvas
        width={width}
        height={height}
        camera={{fov: 44, position: [0, 0.7, 6.4], near: 0.1, far: 100}}
        gl={{antialias: true, alpha: true, powerPreference: 'default'}}
        style={{position: 'absolute', inset: 0}}
      >
        <DeterministicCameraRig mode="orbit" orbitRadius={6.2} orbitStartAngle={-0.35} orbitEndAngle={0.35} />
        <LightingRig preset="cyan-indigo" enableShadowMap={false} showFloor={false} />
        <CurvedCardCarousel3D items={DEFAULT_CARDS} radius={2.75} y={0.55} />
      </ThreeCanvas>

      {/* L05: Isolated presenter RGBA cutout slot + soft contact shadow */}
      {presenterSrc ? (
        <div
          style={{
            position: 'absolute',
            left: presenterLeft,
            right: 0,
            bottom: 0,
            height: '92%',
            display: 'flex',
            justifyContent: 'center',
            alignItems: 'flex-end',
            transform: `scale(${presenterScale})`,
            transformOrigin: '50% 100%',
          }}
        >
          <Img
            src={presenterSrc}
            style={{
              height: '100%',
              width: 'auto',
              objectFit: 'contain',
              filter: 'drop-shadow(0 18px 34px rgba(0, 0, 0, 0.65))',
            }}
          />
        </div>
      ) : null}

      {/* L06: Foreground 3D floating objects IN FRONT of presenter */}
      <ThreeCanvas
        width={width}
        height={height}
        camera={{fov: 44, position: [0, 0.4, 6.0], near: 0.1, far: 100}}
        gl={{antialias: true, alpha: true, powerPreference: 'default'}}
        style={{position: 'absolute', inset: 0}}
      >
        <DeterministicCameraRig mode="orbit" orbitRadius={5.9} orbitStartAngle={0.22} orbitEndAngle={-0.25} />
        <LightingRig preset="cyan-indigo" enableShadowMap={false} showFloor={false} />
        <Smartphone3D position={[-1.55, -0.55, 1.55]} label="9:16" accent={accentColor} />
        <FloatingMediaCard3D title="DEPTH" subtitle="L06 FG 3D" accent={secondaryAccent} position={[1.42, 0.35, 1.65]} size={[1.55, 0.72]} />
        <AudioWaveform3D bars={11} position={[0, -1.75, 1.9]} width={2.8} maxHeight={0.55} />
      </ThreeCanvas>

      {/* L07 + L08: Safe-zone foreground highlight card, pointer cursor & caption chip */}
      <div
        style={{
          position: 'absolute',
          left: width * 0.08,
          right: width * 0.14,
          bottom: height * 0.16,
          display: 'flex',
          justifyContent: 'center',
          transform: `scale(${0.86 + ctaPop * 0.14})`,
          opacity: ctaPop,
        }}
      >
        <div
          style={{
            background: 'rgba(7, 10, 18, 0.78)',
            border: `2px solid ${accentColor}`,
            borderRadius: 18,
            padding: `${Math.round(height * 0.012)}px ${Math.round(width * 0.045)}px`,
            color: '#F8FAFC',
            fontWeight: 800,
            fontSize: Math.round(width * 0.044),
            letterSpacing: '0.04em',
            boxShadow: `0 12px 30px ${accentColor}44`,
          }}
        >
          {eyebrow} · VERIFIED
        </div>
      </div>

      {/* Animated cursor accent (L07) */}
      <div
        style={{
          position: 'absolute',
          left: cursorX,
          top: cursorY,
          width: 18,
          height: 18,
          borderRadius: '999px',
          backgroundColor: accentColor,
          boxShadow: `0 0 18px ${accentColor}`,
          border: '2px solid #F8FAFC',
          opacity: 0.9,
        }}
      />

      {/* L09: Subtle vignette finish */}
      <AbsoluteFill
        style={{
          background: 'radial-gradient(circle at 50% 45%, transparent 56%, rgba(3, 5, 10, 0.55) 100%)',
          pointerEvents: 'none',
        }}
      />
    </AbsoluteFill>
  );
};
