import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {staggeredSpring} from './timing';

export interface SmartphoneMockupProps {
  label?: string;
  accent?: string;
  delayFrames?: number;
  children?: React.ReactNode;
}

export const SmartphoneMockup: React.FC<SmartphoneMockupProps> = ({
  label = 'REEL PREVIEW',
  accent = '#38BDF8',
  delayFrames = 0,
  children,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = staggeredSpring(frame, fps, 0, 0, delayFrames, 'soft');
  const tiltY = interpolate(frame, [0, 120], [-14, 8], {extrapolateRight: 'clamp'});

  return (
    <div
      style={{
        width: 240,
        height: 460,
        borderRadius: 40,
        padding: 12,
        background: '#0F172A',
        border: `3px solid ${accent}99`,
        boxShadow: '0 32px 68px rgba(0,0,0,0.62)',
        transform: `translateY(${interpolate(enter, [0, 1], [50, 0])}px) rotateY(${tiltY}deg) scale(${0.9 + 0.1 * enter})`,
        opacity: enter,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
      }}
    >
      <div style={{width: 72, height: 14, borderRadius: 8, background: '#020617', marginBottom: 10}} />
      <div
        style={{
          flex: 1,
          width: '100%',
          borderRadius: 28,
          background: 'linear-gradient(160deg, #0D1B35 0%, #070A12 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          padding: 18,
          textAlign: 'center',
        }}
      >
        {children ?? (
          <div style={{fontSize: 22, fontWeight: 800, color: accent, letterSpacing: 2}}>{label}</div>
        )}
      </div>
    </div>
  );
};

export interface LaptopMockupProps {
  title?: string;
  accent?: string;
  delayFrames?: number;
  children?: React.ReactNode;
}

export const LaptopMockup: React.FC<LaptopMockupProps> = ({
  title = 'EDITOR VIEW',
  accent = '#6366F1',
  delayFrames = 0,
  children,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const open = staggeredSpring(frame, fps, 0, 0, delayFrames, 'crisp');

  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', perspective: 1000}}>
      <div
        style={{
          width: 480,
          height: 290,
          borderRadius: '18px 18px 4px 4px',
          padding: 14,
          background: '#0F172A',
          border: `3px solid ${accent}88`,
          boxShadow: '0 24px 60px rgba(0,0,0,0.55)',
          transformOrigin: 'bottom center',
          transform: `rotateX(${interpolate(open, [0, 1], [-55, 0])}deg)`,
          opacity: open,
        }}
      >
        <div
          style={{
            width: '100%',
            height: '100%',
            borderRadius: 10,
            background: 'linear-gradient(135deg, #111D38 0%, #070A12 100%)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          {children ?? (
            <div style={{fontSize: 26, fontWeight: 800, color: '#F8FAFC', letterSpacing: 2}}>
              {title}
            </div>
          )}
        </div>
      </div>
      <div
        style={{
          width: 560,
          height: 18,
          borderRadius: '0 0 14px 14px',
          background: 'linear-gradient(180deg, #334155 0%, #0F172A 100%)',
          boxShadow: '0 18px 36px rgba(0,0,0,0.65)',
        }}
      />
    </div>
  );
};
