import React from 'react';
import {Composition} from 'remotion';
import {SmokeTest} from './compositions/SmokeTest';
import {VerticalTemplate} from './compositions/VerticalTemplate';
import {Phase5SmokeTest} from './compositions/Phase5SmokeTest';
import {Phase6SmokeTest} from './compositions/Phase6SmokeTest';
import {Phase8SpatialTalkingHead} from './compositions/Phase8SpatialTalkingHead';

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
        id="Phase5SmokeTest"
        component={Phase5SmokeTest}
        durationInFrames={120}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="Phase6SmokeTest"
        component={Phase6SmokeTest}
        durationInFrames={75}
        fps={30}
        width={540}
        height={960}
      />
      <Composition
        id="Phase8SpatialTalkingHead"
        component={Phase8SpatialTalkingHead}
        durationInFrames={90}
        fps={30}
        width={540}
        height={960}
        defaultProps={{
          headline: 'SPATIAL AI',
          eyebrow: '9-LAYER ENGINE',
          presenterLayout: 'center' as const,
        }}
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
