import React from 'react';
import {useCurrentFrame} from 'remotion';

export interface AudioWaveformProps {
  bars?: number;
  energySeries?: number[]; // optional normalized 0..1 per-frame array
  colorStart?: string;
  colorEnd?: string;
  height?: number;
}

export const AudioWaveform: React.FC<AudioWaveformProps> = ({
  bars = 26,
  energySeries,
  colorStart = '#38BDF8',
  colorEnd = '#A855F7',
  height = 84,
}) => {
  const frame = useCurrentFrame();
  const globalEnergy =
    energySeries && energySeries.length > 0
      ? energySeries[Math.min(energySeries.length - 1, frame)]
      : 0.72;

  return (
    <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10, height}}>
      {Array.from({length: bars}).map((_, i) => {
        const envelope = 0.3 + 0.7 * Math.sin((i / Math.max(1, bars - 1)) * Math.PI);
        const wave = 0.38 + 0.62 * Math.abs(Math.sin(frame * 0.28 + i * 0.55));
        const h = Math.max(10, height * envelope * wave * globalEnergy);
        return (
          <div
            key={i}
            style={{
              width: 12,
              height: h,
              borderRadius: 6,
              background: `linear-gradient(180deg, ${colorStart}, ${colorEnd})`,
            }}
          />
        );
      })}
    </div>
  );
};
