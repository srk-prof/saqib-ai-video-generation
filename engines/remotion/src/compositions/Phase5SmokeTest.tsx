import React from 'react';
import {
  AudioWaveform,
  FloatingUiPanel,
  KineticKeyword,
  PerspectiveCarousel,
  SmartphoneMockup,
  SpatialScene,
} from '../components/spatial';

const WORD_CUES = [
  {word: 'SPATIAL', startMs: 100, endMs: 950},
  {word: 'MOTION', startMs: 950, endMs: 1850},
  {word: 'ENGINE', startMs: 1850, endMs: 2800},
  {word: 'V1.0', startMs: 2800, endMs: 3900},
];

const CAROUSEL_ITEMS = [
  {id: 'c1', label: 'KINETIC', accent: '#38BDF8'},
  {id: 'c2', label: 'UI CARDS', accent: '#6366F1'},
  {id: 'c3', label: 'CAROUSEL', accent: '#A855F7'},
  {id: 'c4', label: 'WAVEFORM', accent: '#34D399'},
];

export const Phase5SmokeTest: React.FC = () => {
  return (
    <SpatialScene parallaxStrength={26}>
      <div
        style={{
          width: '100%',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'space-evenly',
          padding: '80px 40px',
        }}
      >
        <div style={{textAlign: 'center'}}>
          <div style={{fontSize: 24, letterSpacing: 7, color: '#38BDF8', fontWeight: 700, marginBottom: 16}}>
            SAQIB · PHASE 5 SMOKE TEST
          </div>
          <KineticKeyword words={['SPATIAL', 'MOTION', 'ENGINE', 'V1.0']} wordCues={WORD_CUES} fontSize={58} />
        </div>

        <PerspectiveCarousel items={CAROUSEL_ITEMS} radiusX={310} cardWidth={230} cardHeight={130} revolutions={0.65} />

        <div style={{display: 'flex', alignItems: 'center', gap: 36}}>
          <SmartphoneMockup label="9:16 REEL" accent="#38BDF8" />
          <FloatingUiPanel ctaLabel="EXPORT" accent="#38BDF8" width={540} />
        </div>

        <AudioWaveform bars={28} height={74} />
      </div>
    </SpatialScene>
  );
};
