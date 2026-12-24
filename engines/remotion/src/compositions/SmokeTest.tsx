import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

export const SmokeTest: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();

  const progress = frame / Math.max(1, durationInFrames - 1);
  const pop = spring({frame, fps, config: {damping: 14, stiffness: 120}});
  const rot = interpolate(frame, [0, durationInFrames], [0, 180]);
  const barWidth = interpolate(progress, [0, 1], [6, 100]);
  const slideY = interpolate(pop, [0, 1], [48, 0]);
  const opacity = interpolate(frame, [0, 8, durationInFrames - 8, durationInFrames], [0, 1, 1, 0.2], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 30% 25%, #0E233F 0%, #070A12 58%, #04060B 100%)',
        justifyContent: 'center',
        alignItems: 'center',
        fontFamily: 'Inter, Roboto, DejaVu Sans, sans-serif',
        color: '#F8FAFC',
        opacity,
      }}
    >
      <div
        style={{
          width: 260,
          height: 260,
          borderRadius: 48,
          border: '6px solid #38BDF8',
          boxShadow: '0 0 60px rgba(56, 189, 248, 0.35)',
          transform: `rotate(${rot}deg) scale(${0.8 + 0.2 * pop})`,
          marginBottom: 80,
          background: 'linear-gradient(135deg, rgba(56,189,248,0.18), rgba(99,102,241,0.22))',
        }}
      />
      <div style={{transform: `translateY(${slideY}px)`, textAlign: 'center'}}>
        <div
          style={{
            fontSize: 34,
            letterSpacing: 8,
            color: '#38BDF8',
            fontWeight: 700,
            marginBottom: 18,
          }}
        >
          SAQIB · PHASE 3
        </div>
        <div style={{fontSize: 82, fontWeight: 900, letterSpacing: -2}}>REMOTION</div>
        <div style={{fontSize: 32, color: '#94A3B8', marginTop: 14, letterSpacing: 4}}>
          SMOKE TEST · 2S · 30 FPS
        </div>
      </div>
      <div
        style={{
          width: 720,
          height: 16,
          backgroundColor: 'rgba(148,163,184,0.22)',
          borderRadius: 8,
          overflow: 'hidden',
          marginTop: 72,
        }}
      >
        <div
          style={{
            width: `${barWidth}%`,
            height: '100%',
            background: 'linear-gradient(90deg, #38BDF8, #6366F1)',
            borderRadius: 8,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
