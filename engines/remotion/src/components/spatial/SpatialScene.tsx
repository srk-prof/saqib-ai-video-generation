import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

export interface SpatialSceneProps {
  background?: React.ReactNode;
  foreground?: React.ReactNode;
  perspective?: number;
  parallaxStrength?: number;
  children: React.ReactNode;
}

/**
 * Layered 2.5D spatial stage separating background, mid-stage content,
 * and optional foreground elements with smooth horizontal/vertical parallax.
 */
export const SpatialScene: React.FC<SpatialSceneProps> = ({
  background,
  foreground,
  perspective = 1200,
  parallaxStrength = 18,
  children,
}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const t = frame / Math.max(1, durationInFrames - 1);

  const bgX = interpolate(t, [0, 1], [-parallaxStrength * 0.4, parallaxStrength * 0.4]);
  const bgY = interpolate(t, [0, 1], [-parallaxStrength * 0.25, parallaxStrength * 0.25]);
  const fgX = interpolate(t, [0, 1], [parallaxStrength * 0.85, -parallaxStrength * 0.85]);

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 28% 22%, #111D38 0%, #070A12 58%, #04060B 100%)',
        overflow: 'hidden',
        perspective: `${perspective}px`,
        fontFamily: 'Inter, Roboto, DejaVu Sans, sans-serif',
        color: '#F8FAFC',
      }}
    >
      <AbsoluteFill style={{transform: `translate3d(${bgX}px, ${bgY}px, -120px) scale(1.06)`}}>
        {background ?? (
          <div
            style={{
              width: '100%',
              height: '100%',
              backgroundImage:
                'linear-gradient(rgba(148,163,184,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.06) 1px, transparent 1px)',
              backgroundSize: '72px 72px',
            }}
          />
        )}
      </AbsoluteFill>

      <AbsoluteFill
        style={{
          transformStyle: 'preserve-3d',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {children}
      </AbsoluteFill>

      {foreground ? (
        <AbsoluteFill
          style={{
            pointerEvents: 'none',
            transform: `translate3d(${fgX}px, 0px, 60px)`,
          }}
        >
          {foreground}
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
