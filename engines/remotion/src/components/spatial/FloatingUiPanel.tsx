import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {MOTION_BEZIER, staggeredSpring} from './timing';

export interface FloatingUiPanelProps {
  ctaLabel?: string;
  accent?: string;
  width?: number;
}

/**
 * Floating software interface card featuring an animated cursor pointer
 * gliding to click an animated CTA button.
 */
export const FloatingUiPanel: React.FC<FloatingUiPanelProps> = ({
  ctaLabel = 'RENDER NOW',
  accent = '#38BDF8',
  width = 520,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = staggeredSpring(frame, fps, 0, 0, 4, 'crisp');

  const cursorMove = MOTION_BEZIER.snappy(interpolate(frame, [18, 56], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const clickDip = frame >= 60 && frame <= 70 ? 0.9 : 1.0;
  const cursorX = interpolate(cursorMove, [0, 1], [60, 290]);
  const cursorY = interpolate(cursorMove, [0, 1], [24, 96]);

  return (
    <div
      style={{
        position: 'relative',
        width,
        padding: 26,
        borderRadius: 24,
        background: 'rgba(15, 23, 42, 0.9)',
        border: '1.5px solid rgba(148,163,184,0.28)',
        boxShadow: '0 24px 56px rgba(0,0,0,0.52)',
        opacity: enter,
        transform: `translateY(${interpolate(enter, [0, 1], [32, 0])}px)`,
      }}
    >
      <div style={{display: 'flex', gap: 10, marginBottom: 18}}>
        {['#EF4444', '#F59E0B', '#22C55E'].map((c) => (
          <div key={c} style={{width: 12, height: 12, borderRadius: 6, background: c}} />
        ))}
      </div>
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
        <div>
          <div style={{fontSize: 22, fontWeight: 700, color: '#F8FAFC'}}>Pipeline Queue</div>
          <div style={{fontSize: 16, color: '#94A3B8', marginTop: 4}}>1080×1920 · 30 FPS</div>
        </div>
        <div
          style={{
            padding: '12px 24px',
            borderRadius: 14,
            background: `linear-gradient(90deg, ${accent}, #6366F1)`,
            color: '#04060B',
            fontSize: 18,
            fontWeight: 900,
            letterSpacing: 1,
            transform: `scale(${clickDip})`,
            boxShadow: `0 0 24px ${accent}55`,
          }}
        >
          {ctaLabel}
        </div>
      </div>

      {/* Animated SVG pointer cursor */}
      <svg
        width="30"
        height="30"
        viewBox="0 0 24 24"
        style={{
          position: 'absolute',
          left: cursorX,
          top: cursorY,
          filter: 'drop-shadow(0 4px 8px rgba(0,0,0,0.6))',
          transform: `scale(${clickDip})`,
        }}
      >
        <path d="M4 2L20 12L12.5 13.8L9.5 21L4 2Z" fill="#F8FAFC" stroke="#070A12" strokeWidth="1.5" />
      </svg>
    </div>
  );
};
