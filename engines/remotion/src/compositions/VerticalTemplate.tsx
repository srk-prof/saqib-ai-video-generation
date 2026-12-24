import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

export type VerticalTemplateProps = {
  eyebrow: string;
  title: string;
  subtitle: string;
};

export const VerticalTemplate: React.FC<VerticalTemplateProps> = ({
  eyebrow,
  title,
  subtitle,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame, fps, config: {damping: 16, stiffness: 110}});
  const y = interpolate(enter, [0, 1], [40, 0]);

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(180deg, #070A12 0%, #0D1426 100%)',
        justifyContent: 'center',
        alignItems: 'center',
        padding: 80,
        fontFamily: 'Inter, Roboto, DejaVu Sans, sans-serif',
        color: '#F8FAFC',
        textAlign: 'center',
      }}
    >
      <div style={{opacity: enter, transform: `translateY(${y}px)`}}>
        <div style={{fontSize: 30, letterSpacing: 6, color: '#38BDF8', fontWeight: 700, marginBottom: 24}}>
          {eyebrow}
        </div>
        <div style={{fontSize: 88, fontWeight: 900, lineHeight: 1.05}}>{title}</div>
        <div style={{fontSize: 34, color: '#94A3B8', marginTop: 28, letterSpacing: 4}}>{subtitle}</div>
      </div>
    </AbsoluteFill>
  );
};
