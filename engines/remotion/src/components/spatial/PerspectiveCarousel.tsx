import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {MOTION_BEZIER} from './timing';

export interface CarouselCardItem {
  id: string;
  label: string;
  accent: string;
}

export interface PerspectiveCarouselProps {
  items: CarouselCardItem[];
  radiusX?: number;
  cardWidth?: number;
  cardHeight?: number;
  revolutions?: number;
}

/**
 * Rotating 3D perspective carousel with depth sorting and smooth falloff.
 */
export const PerspectiveCarousel: React.FC<PerspectiveCarouselProps> = ({
  items,
  radiusX = 330,
  cardWidth = 250,
  cardHeight = 160,
  revolutions = 0.75,
}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = MOTION_BEZIER.smooth(frame / Math.max(1, durationInFrames - 1));
  const baseAngle = p * Math.PI * 2 * revolutions;

  const nodes = items.map((item, i) => {
    const theta = baseAngle + (i / Math.max(1, items.length)) * Math.PI * 2;
    const x = Math.sin(theta) * radiusX;
    const z = Math.cos(theta) * 200;
    const depth = (z + 200) / 400; // 0 = back, 1 = front
    const scale = interpolate(depth, [0, 1], [0.68, 1.06]);
    const opacity = interpolate(depth, [0, 1], [0.35, 1]);
    const rotY = -Math.sin(theta) * 32;
    return {item, x, z, depth, scale, opacity, rotY};
  });

  nodes.sort((a, b) => a.depth - b.depth);

  return (
    <div
      style={{
        position: 'relative',
        width: 900,
        height: cardHeight + 60,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        perspective: 1100,
      }}
    >
      {nodes.map(({item, x, z, scale, opacity, rotY, depth}) => (
        <div
          key={item.id}
          style={{
            position: 'absolute',
            width: cardWidth,
            height: cardHeight,
            borderRadius: 22,
            background: 'rgba(13, 19, 36, 0.92)',
            border: `2px solid ${item.accent}`,
            boxShadow: `0 18px 44px rgba(0,0,0,0.48), 0 0 24px ${item.accent}28`,
            transform: `translate3d(${x}px, 0, ${z * 0.4}px) rotateY(${rotY}deg) scale(${scale})`,
            opacity,
            zIndex: Math.round(depth * 100),
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 10,
          }}
        >
          <div style={{width: 36, height: 5, borderRadius: 3, background: item.accent}} />
          <div style={{fontSize: 26, fontWeight: 800, color: '#F8FAFC', letterSpacing: 1}}>
            {item.label}
          </div>
        </div>
      ))}
    </div>
  );
};
