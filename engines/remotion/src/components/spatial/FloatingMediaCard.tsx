import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {staggeredSpring, velocityBlurPx} from './timing';

export interface FloatingMediaCardProps {
  title: string;
  subtitle?: string;
  accent?: string;
  width?: number;
  height?: number;
  index?: number;
  delayFrames?: number;
  rotateY?: number;
  rotateX?: number;
  children?: React.ReactNode;
}

export const FloatingMediaCard: React.FC<FloatingMediaCardProps> = ({
  title,
  subtitle,
  accent = '#38BDF8',
  width = 420,
  height = 240,
  index = 0,
  delayFrames = 0,
  rotateY = -12,
  rotateX = 6,
  children,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const enter = staggeredSpring(frame, fps, index, 5, delayFrames, 'crisp');
  const prev = staggeredSpring(frame - 1, fps, index, 5, delayFrames, 'crisp');
  const ty = interpolate(enter, [0, 1], [68, 0]) + Math.sin(frame * 0.08 + index) * 6;
  const blur = velocityBlurPx((enter - prev) * 18, 0.25, 4);

  return (
    <div
      style={{
        width,
        height,
        borderRadius: 28,
        padding: 28,
        background: 'rgba(13, 19, 36, 0.86)',
        border: `2px solid ${accent}88`,
        boxShadow: `0 28px 64px rgba(0, 0, 0, 0.52), 0 0 32px ${accent}22`,
        transform: `translate3d(0, ${ty}px, 0) rotateY(${rotateY}deg) rotateX(${rotateX}deg) scale(${0.92 + 0.08 * enter})`,
        opacity: Math.min(1, Math.max(0, enter)),
        filter: blur > 0 ? `blur(${blur}px)` : undefined,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        backfaceVisibility: 'hidden',
      }}
    >
      <div>
        <div
          style={{
            width: 48,
            height: 6,
            borderRadius: 3,
            background: accent,
            marginBottom: 16,
          }}
        />
        <div style={{fontSize: 32, fontWeight: 800, color: '#F8FAFC', letterSpacing: -0.5}}>
          {title}
        </div>
        {subtitle ? (
          <div style={{fontSize: 20, color: '#94A3B8', marginTop: 8, letterSpacing: 1.5}}>
            {subtitle}
          </div>
        ) : null}
      </div>
      {children}
    </div>
  );
};
