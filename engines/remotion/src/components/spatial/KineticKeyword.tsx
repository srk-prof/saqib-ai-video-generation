import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {activeWordIndex, staggeredSpring} from './timing';
import type {SpeechWordCue} from './types';

export interface KineticKeywordProps {
  words: string[];
  accent?: string;
  fontSize?: number;
  wordCues?: SpeechWordCue[];
}

export const KineticKeyword: React.FC<KineticKeywordProps> = ({
  words,
  accent = '#38BDF8',
  fontSize = 64,
  wordCues,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const currentMs = (frame / fps) * 1000;
  const activeIdx = wordCues ? activeWordIndex(wordCues, currentMs) : -1;

  return (
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 18, padding: '0 48px'}}>
      {words.map((word, idx) => {
        const s = staggeredSpring(frame, fps, idx, 4, 0, 'bouncy');
        const isActive = idx === activeIdx;
        return (
          <span
            key={`${word}-${idx}`}
            style={{
              display: 'inline-block',
              fontSize,
              fontWeight: 900,
              letterSpacing: -1,
              color: isActive ? '#070A12' : '#F8FAFC',
              background: isActive ? accent : 'transparent',
              padding: isActive ? '2px 18px' : '2px 4px',
              borderRadius: 14,
              transform: `translateY(${interpolate(s, [0, 1], [44, 0])}px) scale(${isActive ? 1.06 : 0.9 + 0.1 * s})`,
              opacity: Math.min(1, Math.max(0, s)),
            }}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
};
