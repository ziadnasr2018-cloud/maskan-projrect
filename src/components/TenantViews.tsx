import React, { useMemo, useState } from 'react';
import {
  ArrowLeft,
  ArrowRight,
  Bookmark,
  Check,
  GitCompare,
  LayoutGrid,
  List,
  MapPin,
  MessageSquare,
  Search,
  Send,
  SlidersHorizontal,
  Sparkles,
  Trash2,
} from 'lucide-react';
import {
  CITIES,
  DISTANCE_PREFERENCES,
  FACILITIES_LIST,
  NEIGHBORHOODS_BY_CITY,
  PROPERTY_TYPES,
  STAY_DURATIONS,
  localizeCity,
  localizeDistance,
  localizeDuration,
  localizeFacility,
  localizeType,
  tr,
} from '../i18n';
import {
  computeMatchScore,
  discoverProperties,
  formatEgp,
  smartSearch,
} from '../services/maskanStore';
import {
  FilterState,
  Language,
  MaskanDatabaseState,
  MatchBreakdown,
  Property,
  SmartSearchResult,
  TenantPreferences,
  User,
} from '../types';
import { PropertyVisual } from './PropertyVisual';

interface PropertyCardProps {
  property: Property;
  match: MatchBreakdown;
  lang: Language;
  isFavorited: boolean;
  isCompared: boolean;
  layout?: 'grid' | 'list';
  onOpenDetails: (id: number) => void;
  onToggleFavorite: (id: number) => void;
  onToggleCompare: (id: number) => void;
}

export const PropertyCard: React.FC<PropertyCardProps> = ({
  property,
  match,
  lang,
  isFavorited,
  isCompared,
  layout = 'grid',
  onOpenDetails,
  onToggleFavorite,
  onToggleCompare,
}) => {
  const title = lang === 'ar' ? property.titleAr : property.title;
  const verColor =
    property.verificationStatus === 'verified'
      ? 'text-[var(--maskan-success)]'
      : property.verificationStatus === 'pending'
      ? 'text-[var(--maskan-warning)]'
      : 'text-[var(--maskan-danger)]';
  const availColor =
    property.availabilityStatus === 'available'
      ? 'text-[var(--maskan-success)]'
      : 'text-[var(--maskan-danger)]';

  return (
    <article
      className={`group rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] overflow-hidden transition-shadow hover:shadow-md ${
        layout === 'list' ? 'grid grid-cols-1 md:grid-cols-12' : 'flex flex-col'
      }`}
    >
      <div className={layout === 'list' ? 'md:col-span-4' : ''}>
        <button
          type="button"
          onClick={() => onOpenDetails(property.id)}
          className="block w-full text-start"
        >
          <PropertyVisual
            property={property}
            lang={lang}
            className={layout === 'list' ? 'h-48 md:h-full min-h-[190px] w-full' : 'h-48 w-full'}
          />
        </button>
      </div>

      <div className={`p-4 flex flex-col justify-between gap-3 ${layout === 'list' ? 'md:col-span-8' : 'flex-1'}`}>
        <div>
          <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-[11px] font-semibold">
            <span className="tabular-nums text-[var(--maskan-primary)]">
              {match.total}% {tr(lang, 'matchScore')}
            </span>
            <span className="text-[var(--maskan-text-secondary)]">·</span>
            <span className={verColor}>{tr(lang, property.verificationStatus)}</span>
            <span className="text-[var(--maskan-text-secondary)]">·</span>
            <span className={availColor}>{tr(lang, property.availabilityStatus)}</span>
          </div>

          <h3 className="mt-1.5 font-display text-base font-bold text-[var(--maskan-text)] leading-snug line-clamp-2">
            <button
              type="button"
              onClick={() => onOpenDetails(property.id)}
              className="text-start hover:text-[var(--maskan-primary)] transition-colors"
            >
              {title}
            </button>
          </h3>

          <p className="mt-1 flex items-center gap-1.5 text-xs text-[var(--maskan-text-secondary)]">
            <MapPin className="h-3.5 w-3.5 shrink-0 text-[var(--maskan-primary)]" />
            <span>
              {localizeCity(property.city, lang)} · {property.neighborhood} ·{' '}
              {localizeType(property.propertyType, lang)}
            </span>
          </p>

          <p className="mt-2 text-xs text-[var(--maskan-text-secondary)] tabular-nums">
            {property.bedrooms} {tr(lang, 'bedrooms')} · {property.bathrooms}{' '}
            {tr(lang, 'bathrooms')} · {tr(lang, property.furnishing)}
          </p>
        </div>

        <div className="pt-3 border-t border-[var(--maskan-border)] flex flex-wrap items-center justify-between gap-2">
          <div>
            <span className="font-display text-lg font-bold tabular-nums text-[var(--maskan-primary)]">
              {property.monthlyRent.toLocaleString('en-US')}
            </span>{' '}
            <span className="text-xs font-medium text-[var(--maskan-text-secondary)]">
              {tr(lang, 'egpMonth')}
            </span>
          </div>

          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => onToggleFavorite(property.id)}
              aria-label={tr(lang, 'favorite')}
              className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1.5 text-xs font-medium transition-colors whitespace-nowrap shrink-0 ${
                isFavorited
                  ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)]'
                  : 'border-[var(--maskan-border)] text-[var(--maskan-text-secondary)] hover:text-[var(--maskan-text)]'
              }`}
            >
              <Bookmark className="h-3.5 w-3.5" />
              <span>{isFavorited ? tr(lang, 'favorited') : tr(lang, 'favorite')}</span>
            </button>

            <button
              type="button"
              onClick={() => onToggleCompare(property.id)}
              aria-label={tr(lang, 'compare')}
              className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1.5 text-xs font-medium transition-colors whitespace-nowrap shrink-0 ${
                isCompared
                  ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)]'
                  : 'border-[var(--maskan-border)] text-[var(--maskan-text-secondary)] hover:text-[var(--maskan-text)]'
              }`}
            >
              <GitCompare className="h-3.5 w-3.5" />
              <span>{isCompared ? tr(lang, 'compared') : tr(lang, 'compare')}</span>
            </button>

            <button
              type="button"
              onClick={() => onOpenDetails(property.id)}
              className="rounded-lg bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white px-3 py-1.5 text-xs font-semibold transition-colors whitespace-nowrap shrink-0"
            >
              {tr(lang, 'viewDetails')}
            </button>
          </div>
        </div>
      </div>
    </article>
  );
};

interface TenantHomeViewProps {
  state: MaskanDatabaseState;
  user: User;
  prefs: TenantPreferences | undefined;
  lang: Language;
  favoriteIds: Set<number>;
  compareIds: number[];
  onQuickSearch: (patch: Partial<FilterState>) => void;
  onOpenDetails: (id: number) => void;
  onToggleFavorite: (id: number) => void;
  onToggleCompare: (id: number) => void;
  onGoFind: () => void;
}

export const TenantHomeView: React.FC<TenantHomeViewProps> = ({
  state,
  user,
  prefs,
  lang,
  favoriteIds,
  compareIds,
  onQuickSearch,
  onOpenDetails,
  onToggleFavorite,
  onToggleCompare,
  onGoFind,
}) => {
  const [heroSearch, setHeroSearch] = useState('');
  const [aiQuery, setAiQuery] = useState('');
  const [aiResult, setAiResult] = useState<SmartSearchResult | null>(null);

  const published = useMemo(
    () => state.properties.filter((p) => p.publicationStatus === 'published'),
    [state.properties]
  );

  const bestMatches = useMemo(() => {
    return published
      .filter((p) => p.availabilityStatus === 'available')
      .map((property) => ({
        property,
        match: computeMatchScore(property, prefs, lang),
      }))
      .sort((a, b) => b.match.total - a.match.total)
      .slice(0, 3);
  }, [published, prefs, lang]);

  const recentListings = useMemo(() => {
    return [...published]
      .sort((a, b) => b.id - a.id)
      .slice(0, 3)
      .map((property) => ({
        property,
        match: computeMatchScore(property, prefs, lang),
      }));
  }, [published, prefs, lang]);

  const handleHeroSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onQuickSearch({ search: heroSearch });
  };

  const handleAiSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setAiResult(smartSearch(state, aiQuery, prefs, lang));
  };

  return (
    <div className="space-y-8">
      <section className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 sm:p-8 shadow-sm">
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
          <div className="max-w-2xl">
            <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[var(--maskan-primary)]">
              {user.fullName} · {user.subtype ? tr(lang, user.subtype) : tr(lang, 'tenant')}
            </p>
            <h1 className="headline-balance font-display text-2xl sm:text-3xl font-bold text-[var(--maskan-text)] mt-1">
              {tr(lang, 'slogan')}
            </h1>
            <p className="text-sm text-[var(--maskan-text-secondary)] mt-1.5">
              {tr(lang, 'sampleNotice')}
            </p>
          </div>

          <form onSubmit={handleHeroSubmit} className="w-full lg:w-[440px] flex gap-2">
            <div className="relative flex-1">
              <Search className="h-4 w-4 text-[var(--maskan-text-secondary)] absolute start-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={heroSearch}
                onChange={(e) => setHeroSearch(e.target.value)}
                placeholder={tr(lang, 'searchPlaceholder')}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] ps-10 pe-3.5 py-2.5 text-sm focus:outline-none focus:border-[var(--maskan-primary)]"
              />
            </div>
            <button
              type="submit"
              className="rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white px-5 py-2.5 text-sm font-semibold whitespace-nowrap shrink-0"
            >
              {tr(lang, 'searchBtn')}
            </button>
          </form>
        </div>

        <div className="mt-5 pt-4 border-t border-[var(--maskan-border)] flex flex-wrap items-center gap-2">
          <span className="text-xs font-semibold text-[var(--maskan-text-secondary)] me-1">
            {tr(lang, 'quickFilters')}:
          </span>
          <button
            type="button"
            onClick={() => onQuickSearch({ city: 'Benha', search: '' })}
            className="rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] hover:border-[var(--maskan-primary)] px-3 py-1.5 text-xs font-medium transition-colors"
          >
            {lang === 'ar' ? 'سكن طلاب جامعة بنها' : 'Benha University Rooms'}
          </button>
          <button
            type="button"
            onClick={() => onQuickSearch({ maxRent: '4000', search: '' })}
            className="rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] hover:border-[var(--maskan-primary)] px-3 py-1.5 text-xs font-medium transition-colors"
          >
            {lang === 'ar' ? 'أقل من ٤٠٠٠ ج.م' : 'Under 4,000 EGP'}
          </button>
          <button
            type="button"
            onClick={() => onQuickSearch({ propertyType: 'Studio', furnishing: 'Furnished' })}
            className="rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] hover:border-[var(--maskan-primary)] px-3 py-1.5 text-xs font-medium transition-colors"
          >
            {lang === 'ar' ? 'ستوديوهات مفروشة' : 'Furnished Studios'}
          </button>
          <button
            type="button"
            onClick={() => onQuickSearch({ city: 'Alexandria', search: '' })}
            className="rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] hover:border-[var(--maskan-primary)] px-3 py-1.5 text-xs font-medium transition-colors"
          >
            {lang === 'ar' ? 'الإسكندرية والبحر' : 'Alexandria Shared'}
          </button>
        </div>
      </section>

      <section className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 shadow-sm">
        <div className="flex items-start gap-3">
          <div className="h-9 w-9 rounded-xl bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)] flex items-center justify-center shrink-0">
            <Sparkles className="h-4 w-4" />
          </div>
          <div className="flex-1">
            <h2 className="font-display text-base font-bold text-[var(--maskan-text)]">
              {tr(lang, 'aiTitle')}
            </h2>
            <p className="text-xs text-[var(--maskan-text-secondary)] mt-0.5">
              {tr(lang, 'aiSubtitle')}
            </p>
          </div>
        </div>

        <form onSubmit={handleAiSubmit} className="mt-4 flex flex-col sm:flex-row gap-2.5">
          <input
            type="text"
            value={aiQuery}
            onChange={(e) => setAiQuery(e.target.value)}
            placeholder={tr(lang, 'aiPlaceholder')}
            className="flex-1 rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-4 py-2.5 text-sm focus:outline-none focus:border-[var(--maskan-primary)]"
          />
          <button
            type="submit"
            className="rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white px-5 py-2.5 text-sm font-semibold whitespace-nowrap shrink-0"
          >
            {tr(lang, 'aiAsk')}
          </button>
        </form>

        {aiResult && (
          <div className="mt-4 pt-4 border-t border-[var(--maskan-border)] space-y-3">
            <p className="text-sm font-semibold text-[var(--maskan-text)]">{aiResult.reply}</p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {aiResult.matchedIds.map((id) => {
                const prop = state.properties.find((p) => p.id === id);
                if (!prop) return null;
                return (
                  <div
                    key={prop.id}
                    className="flex items-center justify-between gap-3 rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] p-3"
                  >
                    <div className="min-w-0">
                      <p className="text-sm font-bold text-[var(--maskan-text)] truncate">
                        {lang === 'ar' ? prop.titleAr : prop.title}
                      </p>
                      <p className="text-xs text-[var(--maskan-text-secondary)] mt-0.5">
                        {aiResult.reasons[String(prop.id)]} ·{' '}
                        <span className="font-semibold text-[var(--maskan-primary)] tabular-nums">
                          {formatEgp(prop.monthlyRent, lang)}
                        </span>
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => onOpenDetails(prop.id)}
                      className="rounded-lg bg-[var(--maskan-primary)] text-white px-3 py-1.5 text-xs font-semibold whitespace-nowrap shrink-0"
                    >
                      {tr(lang, 'viewDetails')}
                    </button>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </section>

      <section className="space-y-4">
        <div className="flex items-center justify-between gap-3">
          <h2 className="font-display text-xl font-bold text-[var(--maskan-text)]">
            {tr(lang, 'bestMatches')}
          </h2>
          <button
            type="button"
            onClick={onGoFind}
            className="text-xs font-semibold text-[var(--maskan-primary)] hover:underline whitespace-nowrap"
          >
            {tr(lang, 'viewAll')}
          </button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {bestMatches.map(({ property, match }) => (
            <PropertyCard
              key={property.id}
              property={property}
              match={match}
              lang={lang}
              isFavorited={favoriteIds.has(property.id)}
              isCompared={compareIds.includes(property.id)}
              onOpenDetails={onOpenDetails}
              onToggleFavorite={onToggleFavorite}
              onToggleCompare={onToggleCompare}
            />
          ))}
        </div>
      </section>

      <section className="space-y-4">
        <h2 className="font-display text-xl font-bold text-[var(--maskan-text)]">
          {tr(lang, 'recentlyAdded')}
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {recentListings.map(({ property, match }) => (
            <PropertyCard
              key={property.id}
              property={property}
              match={match}
              lang={lang}
              isFavorited={favoriteIds.has(property.id)}
              isCompared={compareIds.includes(property.id)}
              onOpenDetails={onOpenDetails}
              onToggleFavorite={onToggleFavorite}
              onToggleCompare={onToggleCompare}
            />
          ))}
        </div>
      </section>

      <section className="space-y-4">
        <h2 className="font-display text-xl font-bold text-[var(--maskan-text)]">
          {tr(lang, 'popularLocs')}
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          {CITIES.map((city) => {
            const count = published.filter((p) => p.city === city).length;
            return (
              <button
                key={city}
                type="button"
                onClick={() => onQuickSearch({ city, search: '' })}
                className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] hover:border-[var(--maskan-primary)] p-5 text-start transition-colors flex items-center justify-between gap-3"
              >
                <div>
                  <p className="font-display text-base font-bold text-[var(--maskan-text)]">
                    {localizeCity(city, lang)}
                  </p>
                  <p className="text-xs text-[var(--maskan-text-secondary)] tabular-nums mt-0.5">
                    {count} {tr(lang, 'activeListings')}
                  </p>
                </div>
                <span className="text-xs font-semibold text-[var(--maskan-primary)]">
                  {tr(lang, 'explore')}
                </span>
              </button>
            );
          })}
        </div>
      </section>
    </div>
  );
};

interface FindHomeViewProps {
  state: MaskanDatabaseState;
  prefs: TenantPreferences | undefined;
  lang: Language;
  filters: FilterState;
  favoriteIds: Set<number>;
  compareIds: number[];
  onChangeFilters: (next: FilterState) => void;
  onResetFilters: () => void;
  onOpenDetails: (id: number) => void;
  onToggleFavorite: (id: number) => void;
  onToggleCompare: (id: number) => void;
}

export const FindHomeView: React.FC<FindHomeViewProps> = ({
  state,
  prefs,
  lang,
  filters,
  favoriteIds,
  compareIds,
  onChangeFilters,
  onResetFilters,
  onOpenDetails,
  onToggleFavorite,
  onToggleCompare,
}) => {
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [showMobileFilters, setShowMobileFilters] = useState(false);

  const results = useMemo(
    () => discoverProperties(state, filters, prefs, lang),
    [state, filters, prefs, lang]
  );

  const neighborhoods =
    filters.city === 'All' ? [] : NEIGHBORHOODS_BY_CITY[filters.city] ?? [];

  const toggleFacility = (fac: string) => {
    const nextFacs = filters.facilities.includes(fac)
      ? filters.facilities.filter((f) => f !== fac)
      : [...filters.facilities, fac];
    onChangeFilters({ ...filters, facilities: nextFacs });
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      <aside
        className={`lg:col-span-4 xl:col-span-3 rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5 space-y-4 ${
          showMobileFilters ? 'block' : 'hidden lg:block'
        }`}
      >
        <div className="flex items-center justify-between gap-2 pb-3 border-b border-[var(--maskan-border)]">
          <h2 className="font-display text-base font-bold flex items-center gap-2">
            <SlidersHorizontal className="h-4 w-4 text-[var(--maskan-primary)]" />
            <span>{tr(lang, 'filters')}</span>
          </h2>
          <button
            type="button"
            onClick={onResetFilters}
            className="text-xs font-semibold text-[var(--maskan-primary)] hover:underline"
          >
            {tr(lang, 'clearFilters')}
          </button>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1">{tr(lang, 'keywordLoc')}</label>
          <input
            type="text"
            value={filters.search}
            onChange={(e) => onChangeFilters({ ...filters, search: e.target.value })}
            placeholder={tr(lang, 'searchPlaceholder')}
            className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
          />
        </div>

        <div className="grid grid-cols-2 gap-2.5">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'city')}</label>
            <select
              value={filters.city}
              onChange={(e) =>
                onChangeFilters({ ...filters, city: e.target.value, neighborhood: 'All' })
              }
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs"
            >
              <option value="All">{tr(lang, 'all')}</option>
              {CITIES.map((c) => (
                <option key={c} value={c}>
                  {localizeCity(c, lang)}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'neighborhood')}</label>
            <select
              value={filters.neighborhood}
              onChange={(e) => onChangeFilters({ ...filters, neighborhood: e.target.value })}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs"
            >
              <option value="All">{tr(lang, 'all')}</option>
              {neighborhoods.map((n) => (
                <option key={n} value={n}>
                  {n}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1">{tr(lang, 'rentRange')}</label>
          <div className="grid grid-cols-2 gap-2">
            <input
              type="number"
              dir="ltr"
              placeholder="Min"
              value={filters.minRent}
              onChange={(e) => onChangeFilters({ ...filters, minRent: e.target.value })}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs tabular-nums"
            />
            <input
              type="number"
              dir="ltr"
              placeholder="Max"
              value={filters.maxRent}
              onChange={(e) => onChangeFilters({ ...filters, maxRent: e.target.value })}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs tabular-nums"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1">{tr(lang, 'propType')}</label>
          <select
            value={filters.propertyType}
            onChange={(e) => onChangeFilters({ ...filters, propertyType: e.target.value })}
            className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs"
          >
            <option value="All">{tr(lang, 'all')}</option>
            {PROPERTY_TYPES.map((t) => (
              <option key={t} value={t}>
                {localizeType(t, lang)}
              </option>
            ))}
          </select>
        </div>

        <div className="grid grid-cols-2 gap-2.5">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'minBeds')}</label>
            <select
              value={filters.bedrooms}
              onChange={(e) => onChangeFilters({ ...filters, bedrooms: e.target.value })}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs"
            >
              <option value="Any">{tr(lang, 'any')}</option>
              <option value="1">1+</option>
              <option value="2">2+</option>
              <option value="3">3+</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'furnishing')}</label>
            <select
              value={filters.furnishing}
              onChange={(e) => onChangeFilters({ ...filters, furnishing: e.target.value })}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs"
            >
              <option value="Any">{tr(lang, 'any')}</option>
              <option value="Furnished">{tr(lang, 'furnished')}</option>
              <option value="Unfurnished">{tr(lang, 'unfurnished')}</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2.5">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'stayDur')}</label>
            <select
              value={filters.stayDuration}
              onChange={(e) => onChangeFilters({ ...filters, stayDuration: e.target.value })}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs"
            >
              <option value="Any">{tr(lang, 'any')}</option>
              {STAY_DURATIONS.map((d) => (
                <option key={d} value={d}>
                  {localizeDuration(d, lang)}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'distPref')}</label>
            <select
              value={filters.distancePreference}
              onChange={(e) => onChangeFilters({ ...filters, distancePreference: e.target.value })}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-2 text-xs"
            >
              {DISTANCE_PREFERENCES.map((d) => (
                <option key={d} value={d}>
                  {localizeDistance(d, lang)}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="space-y-2 pt-1">
          <label className="flex items-center gap-2 text-xs font-medium">
            <input
              type="checkbox"
              checked={filters.verifiedOnly}
              onChange={(e) => onChangeFilters({ ...filters, verifiedOnly: e.target.checked })}
              className="h-4 w-4 accent-[var(--maskan-primary)] rounded"
            />
            <span>{tr(lang, 'verifiedOnly')}</span>
          </label>
          <label className="flex items-center gap-2 text-xs font-medium">
            <input
              type="checkbox"
              checked={filters.availableOnly}
              onChange={(e) => onChangeFilters({ ...filters, availableOnly: e.target.checked })}
              className="h-4 w-4 accent-[var(--maskan-primary)] rounded"
            />
            <span>{tr(lang, 'availableOnly')}</span>
          </label>
        </div>

        <div className="pt-2 border-t border-[var(--maskan-border)]">
          <p className="text-xs font-semibold mb-2">{tr(lang, 'facilities')}</p>
          <div className="flex flex-wrap gap-1.5">
            {FACILITIES_LIST.map((fac) => {
              const active = filters.facilities.includes(fac);
              return (
                <button
                  key={fac}
                  type="button"
                  onClick={() => toggleFacility(fac)}
                  className={`rounded-lg border px-2 py-1 text-[11px] font-medium transition-colors ${
                    active
                      ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)] text-white'
                      : 'border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] text-[var(--maskan-text)]'
                  }`}
                >
                  {localizeFacility(fac, lang)}
                </button>
              );
            })}
          </div>
        </div>
      </aside>

      <div className="lg:col-span-8 xl:col-span-9 space-y-4">
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] px-4 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setShowMobileFilters((v) => !v)}
              className="lg:hidden inline-flex items-center gap-1.5 rounded-lg border border-[var(--maskan-border)] px-3 py-1.5 text-xs font-semibold"
            >
              <SlidersHorizontal className="h-3.5 w-3.5" />
              <span>{tr(lang, 'filters')}</span>
            </button>
            <p className="text-sm font-semibold tabular-nums">
              {results.length} {tr(lang, 'propsFound')}
            </p>
          </div>

          <div className="flex items-center gap-2">
            <select
              value={filters.sortBy}
              onChange={(e) =>
                onChangeFilters({
                  ...filters,
                  sortBy: e.target.value as FilterState['sortBy'],
                })
              }
              className="rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-1.5 text-xs font-medium"
            >
              <option value="best_match">{tr(lang, 'sortBestMatch')}</option>
              <option value="lowest_price">{tr(lang, 'sortLowestPrice')}</option>
              <option value="highest_price">{tr(lang, 'sortHighestPrice')}</option>
              <option value="recently_added">{tr(lang, 'sortRecent')}</option>
            </select>

            <button
              type="button"
              onClick={() => setViewMode('grid')}
              aria-label={tr(lang, 'gridView')}
              className={`p-2 rounded-lg border ${
                viewMode === 'grid'
                  ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)]'
                  : 'border-[var(--maskan-border)] text-[var(--maskan-text-secondary)]'
              }`}
            >
              <LayoutGrid className="h-4 w-4" />
            </button>
            <button
              type="button"
              onClick={() => setViewMode('list')}
              aria-label={tr(lang, 'listView')}
              className={`p-2 rounded-lg border ${
                viewMode === 'list'
                  ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)]'
                  : 'border-[var(--maskan-border)] text-[var(--maskan-text-secondary)]'
              }`}
            >
              <List className="h-4 w-4" />
            </button>
          </div>
        </div>

        {results.length === 0 ? (
          <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-10 text-center space-y-3">
            <p className="font-display text-lg font-bold">{tr(lang, 'noPropsMatch')}</p>
            <p className="text-sm text-[var(--maskan-text-secondary)]">{tr(lang, 'tryClear')}</p>
            <button
              type="button"
              onClick={onResetFilters}
              className="rounded-xl bg-[var(--maskan-primary)] text-white px-4 py-2 text-xs font-semibold"
            >
              {tr(lang, 'clearFilters')}
            </button>
          </div>
        ) : (
          <div
            className={
              viewMode === 'grid'
                ? 'grid grid-cols-1 md:grid-cols-2 gap-5'
                : 'flex flex-col gap-4'
            }
          >
            {results.map(({ property, match }) => (
              <PropertyCard
                key={property.id}
                property={property}
                match={match}
                lang={lang}
                layout={viewMode}
                isFavorited={favoriteIds.has(property.id)}
                isCompared={compareIds.includes(property.id)}
                onOpenDetails={onOpenDetails}
                onToggleFavorite={onToggleFavorite}
                onToggleCompare={onToggleCompare}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

interface PropertyDetailsViewProps {
  state: MaskanDatabaseState;
  propertyId: number;
  user: User;
  prefs: TenantPreferences | undefined;
  lang: Language;
  isFavorited: boolean;
  isCompared: boolean;
  onBack: () => void;
  onToggleFavorite: (id: number) => void;
  onToggleCompare: (id: number) => void;
  onSubmitRentalRequest: (
    propertyId: number,
    moveInDate: string,
    stayDuration: string,
    message: string
  ) => string | null;
  onSendHostMessage: (propertyId: number, message: string) => void;
}

export const PropertyDetailsView: React.FC<PropertyDetailsViewProps> = ({
  state,
  propertyId,
  prefs,
  lang,
  isFavorited,
  isCompared,
  onBack,
  onToggleFavorite,
  onToggleCompare,
  onSubmitRentalRequest,
  onSendHostMessage,
}) => {
  const property = state.properties.find((p) => p.id === propertyId);
  const [selectedImageIdx, setSelectedImageIdx] = useState(0);
  const [showBreakdown, setShowBreakdown] = useState(true);
  const [moveInDate, setMoveInDate] = useState(property?.availableDate || '2026-09-01');
  const [stayDuration, setStayDuration] = useState(STAY_DURATIONS[2]);
  const [reqMsg, setReqMsg] = useState('');
  const [reqError, setReqError] = useState<string | null>(null);
  const [showHostMsgModal, setShowHostMsgModal] = useState(false);
  const [hostMsg, setHostMsg] = useState('');

  if (!property) {
    return (
      <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-8 text-center">
        <button
          type="button"
          onClick={onBack}
          className="rounded-xl bg-[var(--maskan-primary)] text-white px-4 py-2 text-xs font-semibold"
        >
          {tr(lang, 'back')}
        </button>
      </div>
    );
  }

  const host = state.users.find((u) => u.id === property.hostId);
  const match = computeMatchScore(property, prefs, lang);
  const title = lang === 'ar' ? property.titleAr : property.title;
  const description = lang === 'ar' ? property.descriptionAr : property.description;

  const handleRequest = (e: React.FormEvent) => {
    e.preventDefault();
    const err = onSubmitRentalRequest(property.id, moveInDate, stayDuration, reqMsg);
    setReqError(err);
    if (!err) setReqMsg('');
  };

  const handleSendMessage = (e: React.FormEvent) => {
    e.preventDefault();
    if (!hostMsg.trim()) return;
    onSendHostMessage(property.id, hostMsg);
    setHostMsg('');
    setShowHostMsgModal(false);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="inline-flex items-center gap-2 rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] px-3.5 py-2 text-xs font-semibold hover:border-[var(--maskan-primary)]"
        >
          {lang === 'ar' ? <ArrowRight className="h-3.5 w-3.5" /> : <ArrowLeft className="h-3.5 w-3.5" />}
          <span>{tr(lang, 'back')}</span>
        </button>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => onToggleFavorite(property.id)}
            className={`inline-flex items-center gap-1.5 rounded-xl border px-3.5 py-2 text-xs font-semibold ${
              isFavorited
                ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)]'
                : 'border-[var(--maskan-border)] bg-[var(--maskan-surface)]'
            }`}
          >
            <Bookmark className="h-3.5 w-3.5" />
            <span>{isFavorited ? tr(lang, 'favorited') : tr(lang, 'favorite')}</span>
          </button>

          <button
            type="button"
            onClick={() => onToggleCompare(property.id)}
            className={`inline-flex items-center gap-1.5 rounded-xl border px-3.5 py-2 text-xs font-semibold ${
              isCompared
                ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)]'
                : 'border-[var(--maskan-border)] bg-[var(--maskan-surface)]'
            }`}
          >
            <GitCompare className="h-3.5 w-3.5" />
            <span>{isCompared ? tr(lang, 'compared') : tr(lang, 'compare')}</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <div className="lg:col-span-8 space-y-6">
          <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] overflow-hidden">
            <PropertyVisual
              property={property}
              lang={lang}
              imageIndex={selectedImageIdx}
              className="h-72 sm:h-96 w-full"
            />
            {property.images.length > 1 && (
              <div className="p-3 border-t border-[var(--maskan-border)] flex gap-2 overflow-x-auto">
                {property.images.map((im, idx) => (
                  <button
                    key={im.id}
                    type="button"
                    onClick={() => setSelectedImageIdx(idx)}
                    className={`h-14 w-20 rounded-lg overflow-hidden border-2 shrink-0 ${
                      selectedImageIdx === idx
                        ? 'border-[var(--maskan-primary)]'
                        : 'border-transparent'
                    }`}
                  >
                    <img
                      src={im.imagePath}
                      alt={im.caption}
                      referrerPolicy="no-referrer"
                      className="h-full w-full object-cover"
                    />
                  </button>
                ))}
              </div>
            )}

            <div className="p-6 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div className="flex flex-wrap items-center gap-x-2 text-xs font-semibold">
                  <span className="text-[var(--maskan-primary)] tabular-nums">
                    {match.total}% {tr(lang, 'matchScore')}
                  </span>
                  <span>·</span>
                  <span className="text-[var(--maskan-success)]">
                    {tr(lang, property.verificationStatus)}
                  </span>
                  <span>·</span>
                  <span>{tr(lang, property.availabilityStatus)}</span>
                </div>
                <p className="font-display text-2xl font-bold tabular-nums text-[var(--maskan-primary)]">
                  {property.monthlyRent.toLocaleString('en-US')}{' '}
                  <span className="text-xs font-medium text-[var(--maskan-text-secondary)]">
                    {tr(lang, 'egpMonth')}
                  </span>
                </p>
              </div>

              <h1 className="font-display text-2xl font-bold text-[var(--maskan-text)]">{title}</h1>
              <p className="text-xs text-[var(--maskan-text-secondary)] flex items-center gap-1.5">
                <MapPin className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
                <span>
                  {property.address} ({localizeCity(property.city, lang)} · {property.neighborhood})
                </span>
              </p>

              <p className="text-sm text-[var(--maskan-text)] leading-relaxed">{description}</p>
            </div>
          </div>

          <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-4">
            <h2 className="font-display text-base font-bold">{tr(lang, 'specs')}</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'propType')}</p>
                <p className="font-semibold">{localizeType(property.propertyType, lang)}</p>
              </div>
              <div>
                <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'furnishing')}</p>
                <p className="font-semibold">{tr(lang, property.furnishing)}</p>
              </div>
              <div>
                <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'deposit')}</p>
                <p className="font-semibold tabular-nums">{formatEgp(property.deposit, lang)}</p>
              </div>
              <div>
                <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'contractType')}</p>
                <p className="font-semibold">{property.contractType}</p>
              </div>
              <div>
                <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'availableFrom')}</p>
                <p className="font-semibold tabular-nums">{property.availableDate}</p>
              </div>
              <div>
                <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'minStay')}</p>
                <p className="font-semibold">{localizeDuration(property.stayDurationMin, lang)}</p>
              </div>
              <div className="sm:col-span-2">
                <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'utilities')}</p>
                <p className="font-medium">{property.utilities}</p>
              </div>
              <div className="sm:col-span-2">
                <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'distanceNote')}</p>
                <p className="font-medium">{property.distanceNote}</p>
              </div>
            </div>

            <div className="pt-4 border-t border-[var(--maskan-border)]">
              <p className="text-xs font-semibold text-[var(--maskan-text-secondary)] mb-2">
                {tr(lang, 'facilities')}
              </p>
              <div className="flex flex-wrap gap-x-4 gap-y-2 text-xs font-medium">
                {property.facilities.map((fac) => (
                  <span key={fac} className="inline-flex items-center gap-1.5">
                    <Check className="h-3.5 w-3.5 text-[var(--maskan-success)]" />
                    <span>{localizeFacility(fac, lang)}</span>
                  </span>
                ))}
              </div>
            </div>

            {property.houseRules.length > 0 && (
              <div className="pt-4 border-t border-[var(--maskan-border)]">
                <p className="text-xs font-semibold text-[var(--maskan-text-secondary)] mb-2">
                  {tr(lang, 'houseRules')}
                </p>
                <ul className="space-y-1 text-xs text-[var(--maskan-text)] list-disc ps-4">
                  {property.houseRules.map((rule, i) => (
                    <li key={i}>{rule}</li>
                  ))}
                </ul>
              </div>
            )}

            {property.sharedDetails && (
              <div className="pt-4 border-t border-[var(--maskan-border)] text-xs space-y-1">
                <p className="font-semibold text-[var(--maskan-primary)]">
                  {tr(lang, 'sharedDetails')}
                </p>
                <p>
                  Room type: {property.sharedDetails.roomType} · Available beds:{' '}
                  {property.sharedDetails.availableBeds}
                </p>
                <p>Shared: {property.sharedDetails.sharedFacilities.join(', ')}</p>
              </div>
            )}

            {property.hostFamilyDetails && (
              <div className="pt-4 border-t border-[var(--maskan-border)] text-xs space-y-1">
                <p className="font-semibold text-[var(--maskan-primary)]">
                  {tr(lang, 'hostFamilyDetails')}
                </p>
                <p>{property.hostFamilyDetails.privateRoomDetails}</p>
                <p>{property.hostFamilyDetails.familyRules}</p>
              </div>
            )}
          </div>
        </div>

        <div className="lg:col-span-4 space-y-5">
          <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5 space-y-3">
            <div className="flex items-center justify-between gap-2">
              <h2 className="font-display text-base font-bold">
                {match.total}% {tr(lang, 'matchScore')}
              </h2>
              <button
                type="button"
                onClick={() => setShowBreakdown((v) => !v)}
                className="text-xs font-semibold text-[var(--maskan-primary)] hover:underline"
              >
                {tr(lang, 'aiExplainMatch')}
              </button>
            </div>
            {showBreakdown && (
              <div className="space-y-2 text-xs">
                <div className="grid grid-cols-2 gap-1.5 text-[var(--maskan-text-secondary)] tabular-nums">
                  <span>Budget: {match.budgetScore}/35</span>
                  <span>Location: {match.locationScore}/30</span>
                  <span>Type: {match.typeScore}/15</span>
                  <span>Furnishing: {match.furnishingScore}/10</span>
                </div>
                <ul className="space-y-1 pt-2 border-t border-[var(--maskan-border)]">
                  {match.reasons.map((r, i) => (
                    <li key={i} className="text-[var(--maskan-text)]">
                      · {r}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5 space-y-3">
            <h2 className="font-display text-base font-bold">{tr(lang, 'hostInfo')}</h2>
            <p className="text-sm font-semibold">{host?.fullName ?? 'MASKAN Host'}</p>
            <p className="text-xs text-[var(--maskan-text-secondary)]">{host?.bio}</p>
            <p className="text-xs text-[var(--maskan-text-secondary)]" dir="ltr">
              {host?.phone}
            </p>
            <button
              type="button"
              onClick={() => setShowHostMsgModal(true)}
              className="w-full inline-flex items-center justify-center gap-2 rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] hover:border-[var(--maskan-primary)] py-2 text-xs font-semibold"
            >
              <MessageSquare className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
              <span>{tr(lang, 'contactHost')}</span>
            </button>
          </div>

          <form
            onSubmit={handleRequest}
            className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5 space-y-3"
          >
            <h2 className="font-display text-base font-bold">{tr(lang, 'requestRental')}</h2>
            {reqError && (
              <div className="rounded-xl bg-[var(--maskan-danger)]/10 border border-[var(--maskan-danger)]/30 p-3 text-xs text-[var(--maskan-danger)]">
                {reqError}
              </div>
            )}
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, 'moveInDate')}</label>
              <input
                type="date"
                dir="ltr"
                value={moveInDate}
                onChange={(e) => setMoveInDate(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, 'stayDur')}</label>
              <select
                value={stayDuration}
                onChange={(e) => setStayDuration(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
              >
                {STAY_DURATIONS.map((d) => (
                  <option key={d} value={d}>
                    {localizeDuration(d, lang)}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">
                {tr(lang, 'messageOptional')}
              </label>
              <textarea
                rows={3}
                value={reqMsg}
                onChange={(e) => setReqMsg(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
              />
            </div>
            <button
              type="submit"
              disabled={property.availabilityStatus !== 'available'}
              className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] disabled:opacity-50 text-white font-semibold py-2.5 text-xs transition-colors"
            >
              <Send className="h-3.5 w-3.5" />
              <span>{tr(lang, 'submitRequest')}</span>
            </button>
          </form>
        </div>
      </div>

      {showHostMsgModal && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleSendMessage}
            className="w-full max-w-md rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-4 shadow-lg"
          >
            <h3 className="font-display text-lg font-bold">{tr(lang, 'contactHost')}</h3>
            <p className="text-xs text-[var(--maskan-text-secondary)]">
              {host?.fullName} · {title}
            </p>
            <textarea
              rows={4}
              value={hostMsg}
              onChange={(e) => setHostMsg(e.target.value)}
              placeholder={tr(lang, 'messageOptional')}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] p-3 text-sm"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowHostMsgModal(false)}
                className="rounded-xl border border-[var(--maskan-border)] px-4 py-2 text-xs font-semibold"
              >
                {tr(lang, 'close')}
              </button>
              <button
                type="submit"
                className="rounded-xl bg-[var(--maskan-primary)] text-white px-4 py-2 text-xs font-semibold"
              >
                {tr(lang, 'sendMessage')}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};

interface CompareViewProps {
  state: MaskanDatabaseState;
  prefs: TenantPreferences | undefined;
  lang: Language;
  compareIds: number[];
  onToggleCompare: (id: number) => void;
  onClearCompare: () => void;
  onOpenDetails: (id: number) => void;
}

export const CompareView: React.FC<CompareViewProps> = ({
  state,
  prefs,
  lang,
  compareIds,
  onToggleCompare,
  onClearCompare,
  onOpenDetails,
}) => {
  const comparedProps = compareIds
    .map((id) => state.properties.find((p) => p.id === id))
    .filter((p): p is Property => Boolean(p));

  const availableToAdd = state.properties.filter(
    (p) => p.publicationStatus === 'published' && !compareIds.includes(p.id)
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-2xl font-bold">{tr(lang, 'compareTitle')}</h1>
          <p className="text-sm text-[var(--maskan-text-secondary)] mt-0.5">
            {tr(lang, 'compareSubtitle')}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {comparedProps.length < 4 && availableToAdd.length > 0 && (
            <select
              value=""
              onChange={(e) => {
                if (e.target.value) onToggleCompare(Number(e.target.value));
              }}
              className="rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] px-3 py-2 text-xs font-medium"
            >
              <option value="">+ {tr(lang, 'addPropCompare')}</option>
              {availableToAdd.map((p) => (
                <option key={p.id} value={p.id}>
                  {(lang === 'ar' ? p.titleAr : p.title).slice(0, 42)} ({formatEgp(p.monthlyRent, lang)})
                </option>
              ))}
            </select>
          )}
          {comparedProps.length > 0 && (
            <button
              type="button"
              onClick={onClearCompare}
              className="rounded-xl border border-[var(--maskan-border)] px-3 py-2 text-xs font-semibold text-[var(--maskan-danger)]"
            >
              {tr(lang, 'clearAll')}
            </button>
          )}
        </div>
      </div>

      {comparedProps.length === 0 ? (
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-10 text-center text-sm text-[var(--maskan-text-secondary)]">
          {tr(lang, 'noCompare')}
        </div>
      ) : (
        <div className="overflow-x-auto rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)]">
          <table className="w-full text-start text-xs">
            <thead>
              <tr className="border-b border-[var(--maskan-border)]">
                <th className="p-4 text-start font-semibold text-[var(--maskan-text-secondary)] w-44">
                  {tr(lang, 'propDetails')}
                </th>
                {comparedProps.map((prop) => (
                  <th key={prop.id} className="p-4 text-start min-w-[220px] align-top">
                    <PropertyVisual property={prop} lang={lang} className="h-32 w-full rounded-xl" />
                    <p className="font-display text-sm font-bold text-[var(--maskan-text)] mt-2">
                      {lang === 'ar' ? prop.titleAr : prop.title}
                    </p>
                    <div className="flex items-center gap-2 mt-2">
                      <button
                        type="button"
                        onClick={() => onOpenDetails(prop.id)}
                        className="text-[var(--maskan-primary)] font-semibold hover:underline"
                      >
                        {tr(lang, 'viewDetails')}
                      </button>
                      <button
                        type="button"
                        onClick={() => onToggleCompare(prop.id)}
                        className="text-[var(--maskan-danger)] font-semibold hover:underline"
                      >
                        {tr(lang, 'remove')}
                      </button>
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[var(--maskan-border)]">
              <tr>
                <td className="p-4 font-semibold">{tr(lang, 'monthlyRent')}</td>
                {comparedProps.map((p) => (
                  <td key={p.id} className="p-4 font-bold text-[var(--maskan-primary)] tabular-nums">
                    {formatEgp(p.monthlyRent, lang)}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold">{tr(lang, 'matchScore')}</td>
                {comparedProps.map((p) => (
                  <td key={p.id} className="p-4 font-bold tabular-nums">
                    {computeMatchScore(p, prefs, lang).total}%
                  </td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold">{tr(lang, 'city')}</td>
                {comparedProps.map((p) => (
                  <td key={p.id} className="p-4">
                    {localizeCity(p.city, lang)} · {p.neighborhood}
                  </td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold">{tr(lang, 'propType')}</td>
                {comparedProps.map((p) => (
                  <td key={p.id} className="p-4">{localizeType(p.propertyType, lang)}</td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold">{tr(lang, 'furnishing')}</td>
                {comparedProps.map((p) => (
                  <td key={p.id} className="p-4">{tr(lang, p.furnishing)}</td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold">{tr(lang, 'deposit')}</td>
                {comparedProps.map((p) => (
                  <td key={p.id} className="p-4 tabular-nums">{formatEgp(p.deposit, lang)}</td>
                ))}
              </tr>
              <tr>
                <td className="p-4 font-semibold">{tr(lang, 'facilities')}</td>
                {comparedProps.map((p) => (
                  <td key={p.id} className="p-4 leading-relaxed">
                    {p.facilities.map((f) => localizeFacility(f, lang)).join(', ')}
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

interface FavoritesViewProps {
  state: MaskanDatabaseState;
  prefs: TenantPreferences | undefined;
  lang: Language;
  favoriteIds: Set<number>;
  compareIds: number[];
  onOpenDetails: (id: number) => void;
  onToggleFavorite: (id: number) => void;
  onToggleCompare: (id: number) => void;
}

export const FavoritesView: React.FC<FavoritesViewProps> = ({
  state,
  prefs,
  lang,
  favoriteIds,
  compareIds,
  onOpenDetails,
  onToggleFavorite,
  onToggleCompare,
}) => {
  const favProps = state.properties.filter(
    (p) => favoriteIds.has(p.id) && p.publicationStatus === 'published'
  );

  return (
    <div className="space-y-5">
      <h1 className="font-display text-2xl font-bold">{tr(lang, 'navFavorites')}</h1>
      {favProps.length === 0 ? (
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-10 text-center text-sm text-[var(--maskan-text-secondary)]">
          {tr(lang, 'noFavs')}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {favProps.map((property) => (
            <PropertyCard
              key={property.id}
              property={property}
              match={computeMatchScore(property, prefs, lang)}
              lang={lang}
              isFavorited={true}
              isCompared={compareIds.includes(property.id)}
              onOpenDetails={onOpenDetails}
              onToggleFavorite={onToggleFavorite}
              onToggleCompare={onToggleCompare}
            />
          ))}
        </div>
      )}
    </div>
  );
};

interface TenantRequestsViewProps {
  state: MaskanDatabaseState;
  user: User;
  lang: Language;
  onOpenDetails: (id: number) => void;
  onCancelRequest: (requestId: number) => void;
}

export const TenantRequestsView: React.FC<TenantRequestsViewProps> = ({
  state,
  user,
  lang,
  onOpenDetails,
  onCancelRequest,
}) => {
  const requests = state.rentalRequests.filter((r) => r.tenantId === user.id);

  return (
    <div className="space-y-5">
      <h1 className="font-display text-2xl font-bold">{tr(lang, 'navRequests')}</h1>
      {requests.length === 0 ? (
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-10 text-center text-sm text-[var(--maskan-text-secondary)]">
          {tr(lang, 'noRequests')}
        </div>
      ) : (
        <div className="space-y-3">
          {requests.map((req) => {
            const prop = state.properties.find((p) => p.id === req.propertyId);
            const host = state.users.find((u) => u.id === req.hostId);
            const statusColor =
              req.status === 'accepted'
                ? 'text-[var(--maskan-success)]'
                : req.status === 'pending'
                ? 'text-[var(--maskan-warning)]'
                : 'text-[var(--maskan-danger)]';
            return (
              <div
                key={req.id}
                className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2 text-xs font-semibold">
                    <span className={statusColor}>{tr(lang, req.status)}</span>
                    <span className="text-[var(--maskan-text-secondary)]">·</span>
                    <span className="text-[var(--maskan-text-secondary)] tabular-nums">
                      {req.moveInDate} · {localizeDuration(req.stayDuration, lang)}
                    </span>
                  </div>
                  <h3 className="font-display text-base font-bold">
                    {prop ? (lang === 'ar' ? prop.titleAr : prop.title) : `Property #${req.propertyId}`}
                  </h3>
                  <p className="text-xs text-[var(--maskan-text-secondary)]">
                    {host?.fullName} · {req.message}
                  </p>
                </div>

                <div className="flex items-center gap-2 shrink-0">
                  {prop && (
                    <button
                      type="button"
                      onClick={() => onOpenDetails(prop.id)}
                      className="rounded-xl border border-[var(--maskan-border)] px-3.5 py-2 text-xs font-semibold hover:border-[var(--maskan-primary)]"
                    >
                      {tr(lang, 'viewDetails')}
                    </button>
                  )}
                  {req.status === 'pending' && (
                    <button
                      type="button"
                      onClick={() => onCancelRequest(req.id)}
                      className="inline-flex items-center gap-1 rounded-xl border border-[var(--maskan-danger)]/40 text-[var(--maskan-danger)] px-3.5 py-2 text-xs font-semibold hover:bg-[var(--maskan-danger)]/10"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                      <span>{tr(lang, 'cancelRequest')}</span>
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

interface ProfileSettingsViewProps {
  user: User;
  lang: Language;
  onSaveProfile: (patch: Partial<User>) => void;
  onChangePassword: (currentPw: string, newPw: string) => string | null;
}

export const ProfileSettingsView: React.FC<ProfileSettingsViewProps> = ({
  user,
  lang,
  onSaveProfile,
  onChangePassword,
}) => {
  const [fullName, setFullName] = useState(user.fullName);
  const [phone, setPhone] = useState(user.phone);
  const [university, setUniversity] = useState(user.university);
  const [workplace, setWorkplace] = useState(user.workplace);
  const [nationality, setNationality] = useState(user.nationality);
  const [bio, setBio] = useState(user.bio);

  const [currentPw, setCurrentPw] = useState('');
  const [newPw, setNewPw] = useState('');
  const [pwMsg, setPwMsg] = useState<string | null>(null);

  const handleProfileSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSaveProfile({ fullName, phone, university, workplace, nationality, bio });
  };

  const handlePasswordSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const err = onChangePassword(currentPw, newPw);
    setPwMsg(err);
    if (!err) {
      setCurrentPw('');
      setNewPw('');
    }
  };

  return (
    <div className="max-w-3xl space-y-6">
      <h1 className="font-display text-2xl font-bold">{tr(lang, 'profileTitle')}</h1>

      <form
        onSubmit={handleProfileSubmit}
        className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-4"
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'fullName')}</label>
            <input
              type="text"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'phone')}</label>
            <input
              type="text"
              dir="ltr"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
            />
          </div>
        </div>

        {user.role === 'tenant' && (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, 'university')}</label>
              <input
                type="text"
                value={university}
                onChange={(e) => setUniversity(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, 'workplace')}</label>
              <input
                type="text"
                value={workplace}
                onChange={(e) => setWorkplace(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">{tr(lang, 'nationality')}</label>
              <input
                type="text"
                value={nationality}
                onChange={(e) => setNationality(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
              />
            </div>
          </div>
        )}

        <div>
          <label className="block text-xs font-semibold mb-1">Bio</label>
          <textarea
            rows={3}
            value={bio}
            onChange={(e) => setBio(e.target.value)}
            className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
          />
        </div>

        <button
          type="submit"
          className="rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white px-5 py-2.5 text-xs font-semibold"
        >
          {tr(lang, 'saveProfile')}
        </button>
      </form>

      <form
        onSubmit={handlePasswordSubmit}
        className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-4"
      >
        <h2 className="font-display text-base font-bold">{tr(lang, 'changePassword')}</h2>
        {pwMsg && (
          <p className="text-xs text-[var(--maskan-danger)] font-medium">{pwMsg}</p>
        )}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'currentPw')}</label>
            <input
              type="password"
              dir="ltr"
              value={currentPw}
              onChange={(e) => setCurrentPw(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'newPw')}</label>
            <input
              type="password"
              dir="ltr"
              value={newPw}
              onChange={(e) => setNewPw(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
            />
          </div>
        </div>
        <button
          type="submit"
          className="rounded-xl border border-[var(--maskan-primary)] text-[var(--maskan-primary)] hover:bg-[var(--maskan-primary)] hover:text-white px-5 py-2 text-xs font-semibold transition-colors"
        >
          {tr(lang, 'changePassword')}
        </button>
      </form>
    </div>
  );
};
