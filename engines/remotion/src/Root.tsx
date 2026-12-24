import React from 'react';
import {Composition} from 'remotion';
import {SmokeTest} from './compositions/SmokeTest';
import {VerticalTemplate} from './compositions/VerticalTemplate';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="SmokeTest"
        component={SmokeTest}
        durationInFrames={60}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="VerticalTemplate"
        component={VerticalTemplate}
        durationInFrames={90}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          eyebrow: 'SAQIB AI VIDEO GENERATION',
          title: 'REUSABLE TEMPLATE',
          subtitle: '1080 × 1920 · 30 FPS',
        }}
      />
    </>
  );
};
