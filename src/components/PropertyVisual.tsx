import React, { useState } from 'react';
import { localizeCity, localizeType } from '../i18n';
import { Language, Property } from '../types';

interface PropertyVisualProps {
  property: Property;
  lang: Language;
  imageIndex?: number;
  className?: string;
}

export const PropertyVisual: React.FC<PropertyVisualProps> = ({
  property,
  lang,
  imageIndex = 0,
  className = 'h-48 w-full',
}) => {
  const [imgError, setImgError] = useState(false);

  const orderedImages = [...property.images].sort(
    (a, b) => Number(b.isPrimary) - Number(a.isPrimary)
  );
  const selected = orderedImages[imageIndex] ?? orderedImages[0];

  if (selected && !imgError) {
    return (
      <div
        className={`relative overflow-hidden bg-[var(--maskan-surface-muted)] ${className}`}
      >
        <img
          src={selected.imagePath}
          alt={lang === 'ar' ? property.titleAr : property.title}
          referrerPolicy="no-referrer"
          loading="lazy"
          onError={() => setImgError(true)}
          className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-[1.03]"
        />
      </div>
    );
  }

  return (
    <div
      className={`relative flex flex-col justify-between overflow-hidden border-b border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] p-4 ${className}`}
      aria-label={lang === 'ar' ? property.titleAr : property.title}
    >
      <svg
        viewBox="0 0 360 190"
        className="absolute inset-0 h-full w-full opacity-35 dark:opacity-25"
        preserveAspectRatio="xMidYMid slice"
        aria-hidden="true"
      >
        <defs>
          <pattern
            id={`grid-${property.id}`}
            width="24"
            height="24"
            patternUnits="userSpaceOnUse"
          >
            <path
              d="M 24 0 L 0 0 0 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="0.6"
              className="text-[var(--maskan-primary)]"
            />
          </pattern>
        </defs>
        <rect width="360" height="190" fill={`url(#grid-${property.id})`} />
        <rect
          x="36"
          y="26"
          width="288"
          height="138"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          className="text-[var(--maskan-primary)]"
        />
        <line
          x1="158"
          y1="26"
          x2="158"
          y2="164"
          stroke="currentColor"
          strokeWidth="1.2"
          className="text-[var(--maskan-primary)]"
        />
        <line
          x1="158"
          y1="96"
          x2="324"
          y2="96"
          stroke="currentColor"
          strokeWidth="1.2"
          className="text-[var(--maskan-primary)]"
        />
        <path
          d="M 158 52 A 22 22 0 0 1 180 74"
          fill="none"
          stroke="currentColor"
          strokeWidth="1"
          className="text-[var(--maskan-text-secondary)]"
        />
      </svg>

      <div className="relative z-10 flex items-center justify-between gap-2 text-[11px] font-semibold uppercase tracking-[0.06em] text-[var(--maskan-primary)]">
        <span>{property.architecturalCode}</span>
        <span>{localizeCity(property.city, lang)}</span>
      </div>

      <div className="relative z-10 mt-auto flex items-end justify-between gap-2 pt-8">
        <div>
          <p className="text-xs font-semibold text-[var(--maskan-text)]">
            {localizeType(property.propertyType, lang)}
          </p>
          <p className="text-[11px] text-[var(--maskan-text-secondary)]">
            {property.neighborhood}
          </p>
        </div>
        <span className="font-mono text-xs font-medium tabular-nums text-[var(--maskan-text-secondary)]">
          {property.bedrooms}BD · {property.bathrooms}BA
        </span>
      </div>
    </div>
  );
};
