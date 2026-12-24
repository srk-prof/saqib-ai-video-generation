import React from 'react';
import type {PresenterMaskLayer} from './types';

export interface PresenterSideLayoutProps {
  presenter?: PresenterMaskLayer;
  side?: 'left' | 'right';
  children: React.ReactNode;
}

/**
 * Dynamic presenter-side layout prepared for future segmentation/alpha masks.
 * When no presenter video/matte is attached, renders a clean reserved stage slot.
 */
export const PresenterSideLayout: React.FC<PresenterSideLayoutProps> = ({
  presenter,
  side = 'left',
  children,
}) => {
  const isLeft = (presenter?.side ?? side) === 'left';
  return (
    <div
      style={{
        width: '100%',
        height: '100%',
        display: 'flex',
        flexDirection: isLeft ? 'row' : 'row-reverse',
        alignItems: 'center',
        padding: 48,
        gap: 32,
      }}
    >
      <div
        style={{
          flex: 0.42,
          height: '62%',
          borderRadius: 32,
          border: '2px dashed rgba(56,189,248,0.4)',
          background: 'rgba(15,23,42,0.45)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#94A3B8',
          fontSize: 20,
          letterSpacing: 2,
          textAlign: 'center',
          padding: 20,
        }}
      >
        {presenter ? `PRESENTER: ${presenter.videoSrc}` : 'FUTURE PRESENTER MASK SLOT'}
      </div>
      <div style={{flex: 0.58, display: 'flex', flexDirection: 'column', gap: 24}}>{children}</div>
    </div>
  );
};
