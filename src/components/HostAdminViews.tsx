import React, { useState } from 'react';
import {
  Check,
  Edit3,
  Plus,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  Trash2,
  Upload,
  X,
} from 'lucide-react';
import {
  CITIES,
  FACILITIES_LIST,
  NEIGHBORHOODS_BY_CITY,
  PROPERTY_TYPES,
  STAY_DURATIONS,
  localizeCity,
  localizeDuration,
  localizeFacility,
  localizeType,
  tr,
} from '../i18n';
import {
  HostPropertyDraft,
  formatEgp,
  generateDescriptionDraft,
  getEgyptianPricingGuidance,
} from '../services/maskanStore';
import { Language, MaskanDatabaseState, Property, PropertyType, User } from '../types';
import { PropertyVisual } from './PropertyVisual';

interface HostDashboardViewProps {
  state: MaskanDatabaseState;
  user: User;
  lang: Language;
  onAddProperty: () => void;
  onManageProperties: () => void;
  onManageRequests: () => void;
}

export const HostDashboardView: React.FC<HostDashboardViewProps> = ({
  state,
  user,
  lang,
  onAddProperty,
  onManageProperties,
  onManageRequests,
}) => {
  const myProps = state.properties.filter((p) => p.hostId === user.id);
  const myReqs = state.rentalRequests.filter((r) => r.hostId === user.id);
  const pendingReqs = myReqs.filter((r) => r.status === 'pending');
  const verifiedLive = myProps.filter(
    (p) => p.verificationStatus === 'verified' && p.publicationStatus === 'published'
  );
  const portfolioSum = myProps.reduce((acc, p) => acc + p.monthlyRent, 0);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold">{tr(lang, 'navHostDash')}</h1>
          <p className="text-sm text-[var(--maskan-text-secondary)]">
            {user.fullName} · {tr(lang, 'sampleNotice')}
          </p>
        </div>
        <button
          type="button"
          onClick={onAddProperty}
          className="inline-flex items-center gap-2 rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white px-4 py-2.5 text-xs font-semibold whitespace-nowrap shrink-0"
        >
          <Plus className="h-4 w-4" />
          <span>{tr(lang, 'navHostAdd')}</span>
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5">
          <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'hostTotalListings')}</p>
          <p className="font-display text-3xl font-bold tabular-nums mt-2">{myProps.length}</p>
        </div>
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5">
          <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'hostVerified')}</p>
          <p className="font-display text-3xl font-bold tabular-nums mt-2 text-[var(--maskan-success)]">
            {verifiedLive.length}
          </p>
        </div>
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5">
          <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'hostPendingReqs')}</p>
          <p className="font-display text-3xl font-bold tabular-nums mt-2 text-[var(--maskan-warning)]">
            {pendingReqs.length}
          </p>
        </div>
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5">
          <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'hostEstRent')}</p>
          <p className="font-display text-2xl font-bold tabular-nums mt-2 text-[var(--maskan-primary)]">
            {formatEgp(portfolioSum, lang)}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-display text-base font-bold">{tr(lang, 'navHostManage')}</h2>
            <button
              type="button"
              onClick={onManageProperties}
              className="text-xs font-semibold text-[var(--maskan-primary)] hover:underline"
            >
              {tr(lang, 'viewAll')}
            </button>
          </div>
          <div className="divide-y divide-[var(--maskan-border)]">
            {myProps.slice(0, 4).map((p) => (
              <div key={p.id} className="py-3 flex items-center justify-between gap-3 text-xs">
                <div className="min-w-0">
                  <p className="font-semibold truncate">{lang === 'ar' ? p.titleAr : p.title}</p>
                  <p className="text-[var(--maskan-text-secondary)]">
                    {localizeCity(p.city, lang)} · {tr(lang, p.verificationStatus)} ·{' '}
                    {tr(lang, p.availabilityStatus)}
                  </p>
                </div>
                <span className="font-bold tabular-nums text-[var(--maskan-primary)] shrink-0">
                  {formatEgp(p.monthlyRent, lang)}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="font-display text-base font-bold">{tr(lang, 'navHostRequests')}</h2>
            <button
              type="button"
              onClick={onManageRequests}
              className="text-xs font-semibold text-[var(--maskan-primary)] hover:underline"
            >
              {tr(lang, 'viewAll')}
            </button>
          </div>
          {myReqs.length === 0 ? (
            <p className="text-xs text-[var(--maskan-text-secondary)] py-4">{tr(lang, 'noRequests')}</p>
          ) : (
            <div className="divide-y divide-[var(--maskan-border)]">
              {myReqs.slice(0, 4).map((r) => {
                const tenant = state.users.find((u) => u.id === r.tenantId);
                const prop = state.properties.find((p) => p.id === r.propertyId);
                return (
                  <div key={r.id} className="py-3 flex items-center justify-between gap-3 text-xs">
                    <div className="min-w-0">
                      <p className="font-semibold truncate">{tenant?.fullName}</p>
                      <p className="text-[var(--maskan-text-secondary)] truncate">
                        {prop ? (lang === 'ar' ? prop.titleAr : prop.title) : ''}
                      </p>
                    </div>
                    <span className="font-semibold shrink-0">{tr(lang, r.status)}</span>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

interface HostPropertyFormViewProps {
  lang: Language;
  editingProperty: Property | null;
  onSubmit: (draft: HostPropertyDraft) => string | null;
  onCancel: () => void;
}

export const HostPropertyFormView: React.FC<HostPropertyFormViewProps> = ({
  lang,
  editingProperty,
  onSubmit,
  onCancel,
}) => {
  const [title, setTitle] = useState(editingProperty?.title ?? '');
  const [titleAr, setTitleAr] = useState(editingProperty?.titleAr ?? '');
  const [description, setDescription] = useState(editingProperty?.description ?? '');
  const [descriptionAr, setDescriptionAr] = useState(editingProperty?.descriptionAr ?? '');
  const [propertyType, setPropertyType] = useState<PropertyType>(
    editingProperty?.propertyType ?? 'Private Room'
  );
  const [city, setCity] = useState(editingProperty?.city ?? 'Benha');
  const [neighborhood, setNeighborhood] = useState(editingProperty?.neighborhood ?? 'Al-Ahram');
  const [address, setAddress] = useState(editingProperty?.address ?? '');
  const [monthlyRent, setMonthlyRent] = useState(String(editingProperty?.monthlyRent ?? 3200));
  const [deposit, setDeposit] = useState(String(editingProperty?.deposit ?? 3200));
  const [utilities, setUtilities] = useState(
    editingProperty?.utilities ?? 'Water & building fees included'
  );
  const [contractType, setContractType] = useState(
    editingProperty?.contractType ?? 'Academic Semester or Annual'
  );
  const [bedrooms, setBedrooms] = useState(String(editingProperty?.bedrooms ?? 1));
  const [bathrooms, setBathrooms] = useState(String(editingProperty?.bathrooms ?? 1));
  const [beds, setBeds] = useState(String(editingProperty?.beds ?? 1));
  const [furnishing, setFurnishing] = useState<'furnished' | 'unfurnished'>(
    editingProperty?.furnishing ?? 'furnished'
  );
  const [availableDate, setAvailableDate] = useState(
    editingProperty?.availableDate ?? '2026-09-01'
  );
  const [stayDurationMin, setStayDurationMin] = useState(
    editingProperty?.stayDurationMin ?? '6 months'
  );
  const [distanceNote, setDistanceNote] = useState(
    editingProperty?.distanceNote ?? '10 min walk to campus / metro'
  );
  const [facilities, setFacilities] = useState<string[]>(
    editingProperty?.facilities ?? ['High-Speed Wi-Fi', 'Air Conditioning']
  );
  const [rulesText, setRulesText] = useState(
    editingProperty?.houseRules.join('\n') ?? 'Quiet hours after 11 PM\nNo indoor smoking'
  );
  const [sharedAvailableBeds, setSharedAvailableBeds] = useState(
    String(editingProperty?.sharedDetails?.availableBeds ?? 1)
  );
  const [sharedRoomType, setSharedRoomType] = useState(
    editingProperty?.sharedDetails?.roomType ?? 'Double'
  );
  const [sharedFacilitiesText, setSharedFacilitiesText] = useState(
    editingProperty?.sharedDetails?.sharedFacilities.join(', ') ?? 'Kitchen, Laundry'
  );
  const [hostFamilyRoomDetails, setHostFamilyRoomDetails] = useState(
    editingProperty?.hostFamilyDetails?.privateRoomDetails ?? ''
  );
  const [hostFamilyMeals, setHostFamilyMeals] = useState(
    editingProperty?.hostFamilyDetails?.mealsIncluded ?? true
  );
  const [hostFamilyRules, setHostFamilyRules] = useState(
    editingProperty?.hostFamilyDetails?.familyRules ?? ''
  );
  const [images, setImages] = useState<
    Array<{ imagePath: string; isPrimary: boolean; caption: string }>
  >(
    editingProperty?.images.map((im) => ({
      imagePath: im.imagePath,
      isPrimary: im.isPrimary,
      caption: im.caption,
    })) ?? []
  );
  const [guidanceMsg, setGuidanceMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const neighborhoods = NEIGHBORHOODS_BY_CITY[city] ?? [];
  const isShared = propertyType === 'Shared Accommodation' || propertyType === 'Individual Bed';
  const isHostFamily = propertyType === 'Host Family';

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files) return;
    Array.from(files).forEach((file) => {
      const reader = new FileReader();
      reader.onload = () => {
        if (typeof reader.result === 'string') {
          setImages((prev) => [
            ...prev,
            {
              imagePath: reader.result as string,
              isPrimary: prev.length === 0,
              caption: file.name,
            },
          ]);
        }
      };
      reader.readAsDataURL(file);
    });
  };

  const handleGenerateDraft = () => {
    const draft = generateDescriptionDraft(
      city,
      neighborhood,
      propertyType,
      furnishing,
      Number(bedrooms) || 1,
      facilities
    );
    setDescription(draft.en);
    setDescriptionAr(draft.ar);
  };

  const handleSave = (publish: boolean) => {
    const err = onSubmit({
      id: editingProperty?.id,
      title,
      titleAr,
      description,
      descriptionAr,
      propertyType,
      city,
      neighborhood,
      address,
      monthlyRent: Number(monthlyRent) || 0,
      deposit: Number(deposit) || 0,
      utilities,
      contractType,
      bedrooms: Math.max(1, Number(bedrooms) || 1),
      bathrooms: Math.max(1, Number(bathrooms) || 1),
      beds: Math.max(0, Number(beds) || 0),
      furnishing,
      availableDate,
      stayDurationMin,
      distanceNote,
      facilities,
      houseRules: rulesText
        .split('\n')
        .map((s) => s.trim())
        .filter(Boolean),
      sharedAvailableBeds: Math.max(1, Number(sharedAvailableBeds) || 1),
      sharedRoomType,
      sharedFacilitiesText,
      hostFamilyRoomDetails,
      hostFamilyMeals,
      hostFamilyRules,
      images,
      publish,
    });
    setError(err);
  };

  return (
    <div className="max-w-4xl space-y-6">
      <div className="flex items-center justify-between gap-3">
        <h1 className="font-display text-2xl font-bold">
          {editingProperty ? tr(lang, 'editPropTitle') : tr(lang, 'addPropTitle')}
        </h1>
        <button
          type="button"
          onClick={onCancel}
          className="rounded-xl border border-[var(--maskan-border)] px-4 py-2 text-xs font-semibold"
        >
          {tr(lang, 'back')}
        </button>
      </div>

      {error && (
        <div className="rounded-xl bg-[var(--maskan-danger)]/10 border border-[var(--maskan-danger)]/30 px-4 py-3 text-xs text-[var(--maskan-danger)]">
          {error}
        </div>
      )}

      <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-5">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'titleEn')}</label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'titleAr')}</label>
            <input
              type="text"
              dir="rtl"
              value={titleAr}
              onChange={(e) => setTitleAr(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'propType')}</label>
            <select
              value={propertyType}
              onChange={(e) => setPropertyType(e.target.value as PropertyType)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            >
              {PROPERTY_TYPES.map((t) => (
                <option key={t} value={t}>
                  {localizeType(t, lang)}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'city')}</label>
            <select
              value={city}
              onChange={(e) => {
                const nextCity = e.target.value;
                setCity(nextCity);
                setNeighborhood(NEIGHBORHOODS_BY_CITY[nextCity]?.[0] ?? '');
              }}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            >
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
              value={neighborhood}
              onChange={(e) => setNeighborhood(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            >
              {neighborhoods.map((n) => (
                <option key={n} value={n}>
                  {n}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1">{tr(lang, 'address')}</label>
          <input
            type="text"
            value={address}
            onChange={(e) => setAddress(e.target.value)}
            className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 items-end">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'monthlyRent')}</label>
            <input
              type="number"
              dir="ltr"
              value={monthlyRent}
              onChange={(e) => setMonthlyRent(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm tabular-nums"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'deposit')}</label>
            <input
              type="number"
              dir="ltr"
              value={deposit}
              onChange={(e) => setDeposit(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm tabular-nums"
            />
          </div>
          <button
            type="button"
            onClick={() => setGuidanceMsg(getEgyptianPricingGuidance(city, propertyType, lang))}
            className="rounded-xl border border-[var(--maskan-primary)] text-[var(--maskan-primary)] px-3.5 py-2 text-xs font-semibold hover:bg-[var(--maskan-primary)]/10"
          >
            {tr(lang, 'aiPricingTips')}
          </button>
        </div>

        {guidanceMsg && (
          <p className="rounded-xl bg-[var(--maskan-surface-muted)] border border-[var(--maskan-border)] px-4 py-2.5 text-xs font-medium text-[var(--maskan-primary)]">
            {guidanceMsg}
          </p>
        )}

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'minBeds')}</label>
            <input
              type="number"
              dir="ltr"
              value={bedrooms}
              onChange={(e) => setBedrooms(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm tabular-nums"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'minBaths')}</label>
            <input
              type="number"
              dir="ltr"
              value={bathrooms}
              onChange={(e) => setBathrooms(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm tabular-nums"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'beds')}</label>
            <input
              type="number"
              dir="ltr"
              value={beds}
              onChange={(e) => setBeds(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm tabular-nums"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'furnishing')}</label>
            <select
              value={furnishing}
              onChange={(e) => setFurnishing(e.target.value as 'furnished' | 'unfurnished')}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            >
              <option value="furnished">{tr(lang, 'furnished')}</option>
              <option value="unfurnished">{tr(lang, 'unfurnished')}</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'availableFrom')}</label>
            <input
              type="date"
              dir="ltr"
              value={availableDate}
              onChange={(e) => setAvailableDate(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'minStay')}</label>
            <select
              value={stayDurationMin}
              onChange={(e) => setStayDurationMin(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            >
              {STAY_DURATIONS.map((d) => (
                <option key={d} value={d}>
                  {localizeDuration(d, lang)}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'distanceNote')}</label>
            <input
              type="text"
              value={distanceNote}
              onChange={(e) => setDistanceNote(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'utilities')}</label>
            <input
              type="text"
              value={utilities}
              onChange={(e) => setUtilities(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">{tr(lang, 'contractType')}</label>
            <input
              type="text"
              value={contractType}
              onChange={(e) => setContractType(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div className="space-y-3">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold">{tr(lang, 'descEn')} / {tr(lang, 'descAr')}</span>
            <button
              type="button"
              onClick={handleGenerateDraft}
              className="inline-flex items-center gap-1.5 text-xs font-semibold text-[var(--maskan-primary)] hover:underline"
            >
              <Sparkles className="h-3.5 w-3.5" />
              <span>{tr(lang, 'aiGenDesc')}</span>
            </button>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <textarea
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder={tr(lang, 'descEn')}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] p-3 text-xs"
            />
            <textarea
              rows={3}
              dir="rtl"
              value={descriptionAr}
              onChange={(e) => setDescriptionAr(e.target.value)}
              placeholder={tr(lang, 'descAr')}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] p-3 text-xs"
            />
          </div>
        </div>

        <div>
          <p className="text-xs font-semibold mb-2">{tr(lang, 'facilities')}</p>
          <div className="flex flex-wrap gap-1.5">
            {FACILITIES_LIST.map((fac) => {
              const active = facilities.includes(fac);
              return (
                <button
                  key={fac}
                  type="button"
                  onClick={() =>
                    setFacilities((prev) =>
                      prev.includes(fac) ? prev.filter((x) => x !== fac) : [...prev, fac]
                    )
                  }
                  className={`rounded-lg border px-2.5 py-1 text-xs font-medium ${
                    active
                      ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)] text-white'
                      : 'border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)]'
                  }`}
                >
                  {localizeFacility(fac, lang)}
                </button>
              );
            })}
          </div>
        </div>

        {isShared && (
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-3 border-t border-[var(--maskan-border)]">
            <div>
              <label className="block text-xs font-semibold mb-1">Available Beds</label>
              <input
                type="number"
                value={sharedAvailableBeds}
                onChange={(e) => setSharedAvailableBeds(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Room Type</label>
              <input
                type="text"
                value={sharedRoomType}
                onChange={(e) => setSharedRoomType(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Shared Facilities</label>
              <input
                type="text"
                value={sharedFacilitiesText}
                onChange={(e) => setSharedFacilitiesText(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
              />
            </div>
          </div>
        )}

        {isHostFamily && (
          <div className="space-y-3 pt-3 border-t border-[var(--maskan-border)]">
            <input
              type="text"
              placeholder="Private room details"
              value={hostFamilyRoomDetails}
              onChange={(e) => setHostFamilyRoomDetails(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
            />
            <label className="flex items-center gap-2 text-xs font-medium">
              <input
                type="checkbox"
                checked={hostFamilyMeals}
                onChange={(e) => setHostFamilyMeals(e.target.checked)}
                className="h-4 w-4 accent-[var(--maskan-primary)]"
              />
              <span>{localizeFacility('Meals Available', lang)}</span>
            </label>
            <input
              type="text"
              placeholder="Family rules"
              value={hostFamilyRules}
              onChange={(e) => setHostFamilyRules(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3 py-2 text-xs"
            />
          </div>
        )}

        <div>
          <label className="block text-xs font-semibold mb-1">{tr(lang, 'houseRules')}</label>
          <textarea
            rows={2}
            value={rulesText}
            onChange={(e) => setRulesText(e.target.value)}
            className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] p-3 text-xs"
          />
        </div>

        <div className="pt-3 border-t border-[var(--maskan-border)] space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <label className="inline-flex items-center gap-2 rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-xs font-semibold hover:border-[var(--maskan-primary)]">
              <Upload className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
              <span>{tr(lang, 'uploadPhoto')}</span>
              <input
                type="file"
                accept="image/*"
                multiple
                onChange={handleFileUpload}
                className="hidden"
              />
            </label>
          </div>

          {images.length > 0 && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {images.map((im, idx) => (
                <div
                  key={idx}
                  className="rounded-xl border border-[var(--maskan-border)] overflow-hidden bg-[var(--maskan-surface-muted)]"
                >
                  <img
                    src={im.imagePath}
                    alt={im.caption}
                    className="h-24 w-full object-cover"
                  />
                  <div className="p-2 flex items-center justify-between gap-1 text-[11px]">
                    <button
                      type="button"
                      onClick={() =>
                        setImages((prev) =>
                          prev.map((item, i) => ({ ...item, isPrimary: i === idx }))
                        )
                      }
                      className={`font-semibold ${
                        im.isPrimary
                          ? 'text-[var(--maskan-success)]'
                          : 'text-[var(--maskan-primary)]'
                      }`}
                    >
                      {im.isPrimary ? 'Primary' : tr(lang, 'setPrimary')}
                    </button>
                    <button
                      type="button"
                      onClick={() =>
                        setImages((prev) => prev.filter((_, i) => i !== idx))
                      }
                      className="text-[var(--maskan-danger)]"
                    >
                      <X className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="flex flex-wrap justify-end gap-3 pt-4 border-t border-[var(--maskan-border)]">
          <button
            type="button"
            onClick={() => handleSave(false)}
            className="rounded-xl border border-[var(--maskan-border)] px-4 py-2.5 text-xs font-semibold"
          >
            {tr(lang, 'saveDraft')}
          </button>
          <button
            type="button"
            onClick={() => handleSave(true)}
            className="rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white px-5 py-2.5 text-xs font-semibold"
          >
            {tr(lang, 'publishListing')}
          </button>
        </div>
      </div>
    </div>
  );
};

interface HostManagePropertiesViewProps {
  state: MaskanDatabaseState;
  user: User;
  lang: Language;
  onAddProperty: () => void;
  onEditProperty: (prop: Property) => void;
  onToggleAvailability: (id: number) => void;
  onDeleteProperty: (id: number) => void;
}

export const HostManagePropertiesView: React.FC<HostManagePropertiesViewProps> = ({
  state,
  user,
  lang,
  onAddProperty,
  onEditProperty,
  onToggleAvailability,
  onDeleteProperty,
}) => {
  const myProps = state.properties.filter((p) => p.hostId === user.id);

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-3">
        <h1 className="font-display text-2xl font-bold">{tr(lang, 'navHostManage')}</h1>
        <button
          type="button"
          onClick={onAddProperty}
          className="inline-flex items-center gap-1.5 rounded-xl bg-[var(--maskan-primary)] text-white px-4 py-2 text-xs font-semibold"
        >
          <Plus className="h-3.5 w-3.5" />
          <span>{tr(lang, 'navHostAdd')}</span>
        </button>
      </div>

      <div className="space-y-4">
        {myProps.map((prop) => (
          <div
            key={prop.id}
            className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] overflow-hidden grid grid-cols-1 md:grid-cols-12"
          >
            <div className="md:col-span-3">
              <PropertyVisual property={prop} lang={lang} className="h-44 md:h-full w-full" />
            </div>
            <div className="md:col-span-9 p-5 flex flex-col justify-between gap-3">
              <div>
                <div className="flex flex-wrap items-center gap-x-2 text-xs font-semibold">
                  <span
                    className={
                      prop.verificationStatus === 'verified'
                        ? 'text-[var(--maskan-success)]'
                        : prop.verificationStatus === 'pending'
                        ? 'text-[var(--maskan-warning)]'
                        : 'text-[var(--maskan-danger)]'
                    }
                  >
                    {tr(lang, prop.verificationStatus)}
                  </span>
                  <span>·</span>
                  <span>{tr(lang, prop.publicationStatus)}</span>
                  <span>·</span>
                  <span>{tr(lang, prop.availabilityStatus)}</span>
                </div>

                <h3 className="font-display text-base font-bold mt-1">
                  {lang === 'ar' ? prop.titleAr : prop.title}
                </h3>
                <p className="text-xs text-[var(--maskan-text-secondary)] mt-0.5">
                  {localizeCity(prop.city, lang)} · {prop.neighborhood} ·{' '}
                  <span className="font-bold text-[var(--maskan-primary)] tabular-nums">
                    {formatEgp(prop.monthlyRent, lang)}
                  </span>
                </p>
                {prop.rejectionReason && (
                  <p className="mt-2 text-xs text-[var(--maskan-danger)]">
                    Reason: {prop.rejectionReason}
                  </p>
                )}
              </div>

              <div className="flex flex-wrap items-center gap-2 pt-3 border-t border-[var(--maskan-border)]">
                <button
                  type="button"
                  onClick={() => onEditProperty(prop)}
                  className="inline-flex items-center gap-1 rounded-xl border border-[var(--maskan-border)] px-3 py-1.5 text-xs font-semibold hover:border-[var(--maskan-primary)]"
                >
                  <Edit3 className="h-3.5 w-3.5" />
                  <span>{tr(lang, 'edit')}</span>
                </button>
                <button
                  type="button"
                  onClick={() => onToggleAvailability(prop.id)}
                  className="inline-flex items-center gap-1 rounded-xl border border-[var(--maskan-border)] px-3 py-1.5 text-xs font-semibold hover:border-[var(--maskan-primary)]"
                >
                  <RefreshCw className="h-3.5 w-3.5" />
                  <span>{tr(lang, 'toggleAvail')}</span>
                </button>
                <button
                  type="button"
                  onClick={() => onDeleteProperty(prop.id)}
                  className="inline-flex items-center gap-1 rounded-xl border border-[var(--maskan-danger)]/40 text-[var(--maskan-danger)] px-3 py-1.5 text-xs font-semibold hover:bg-[var(--maskan-danger)]/10"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  <span>{tr(lang, 'delete')}</span>
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

interface HostRequestsViewProps {
  state: MaskanDatabaseState;
  user: User;
  lang: Language;
  onRespond: (requestId: number, decision: 'accepted' | 'rejected') => void;
}

export const HostRequestsView: React.FC<HostRequestsViewProps> = ({
  state,
  user,
  lang,
  onRespond,
}) => {
  const requests = state.rentalRequests.filter((r) => r.hostId === user.id);

  return (
    <div className="space-y-5">
      <h1 className="font-display text-2xl font-bold">{tr(lang, 'navHostRequests')}</h1>
      {requests.length === 0 ? (
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-10 text-center text-sm text-[var(--maskan-text-secondary)]">
          {tr(lang, 'noRequests')}
        </div>
      ) : (
        <div className="space-y-3">
          {requests.map((req) => {
            const tenant = state.users.find((u) => u.id === req.tenantId);
            const prop = state.properties.find((p) => p.id === req.propertyId);
            return (
              <div
                key={req.id}
                className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2 text-xs font-semibold">
                    <span
                      className={
                        req.status === 'accepted'
                          ? 'text-[var(--maskan-success)]'
                          : req.status === 'pending'
                          ? 'text-[var(--maskan-warning)]'
                          : 'text-[var(--maskan-danger)]'
                      }
                    >
                      {tr(lang, req.status)}
                    </span>
                    <span className="text-[var(--maskan-text-secondary)]">·</span>
                    <span className="text-[var(--maskan-text-secondary)] tabular-nums">
                      {req.moveInDate} · {localizeDuration(req.stayDuration, lang)}
                    </span>
                  </div>
                  <h3 className="font-display text-base font-bold">
                    {tenant?.fullName} — {prop ? (lang === 'ar' ? prop.titleAr : prop.title) : ''}
                  </h3>
                  <p className="text-xs text-[var(--maskan-text-secondary)]">
                    {tenant?.email} · {req.message}
                  </p>
                </div>

                {req.status === 'pending' && (
                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => onRespond(req.id, 'accepted')}
                      className="inline-flex items-center gap-1 rounded-xl bg-[var(--maskan-success)] text-white px-3.5 py-2 text-xs font-semibold"
                    >
                      <Check className="h-3.5 w-3.5" />
                      <span>{tr(lang, 'accept')}</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => onRespond(req.id, 'rejected')}
                      className="inline-flex items-center gap-1 rounded-xl bg-[var(--maskan-danger)] text-white px-3.5 py-2 text-xs font-semibold"
                    >
                      <X className="h-3.5 w-3.5" />
                      <span>{tr(lang, 'reject')}</span>
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

interface AdminDashboardViewProps {
  state: MaskanDatabaseState;
  lang: Language;
  onGoUsers: () => void;
  onGoProps: () => void;
}

export const AdminDashboardView: React.FC<AdminDashboardViewProps> = ({
  state,
  lang,
  onGoUsers,
  onGoProps,
}) => {
  const pendingProps = state.properties.filter((p) => p.verificationStatus === 'pending');

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold">{tr(lang, 'navAdminDash')}</h1>
          <p className="text-sm text-[var(--maskan-text-secondary)]">{tr(lang, 'sampleNotice')}</p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={onGoUsers}
            className="rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] px-4 py-2 text-xs font-semibold hover:border-[var(--maskan-primary)]"
          >
            {tr(lang, 'navAdminUsers')}
          </button>
          <button
            type="button"
            onClick={onGoProps}
            className="rounded-xl bg-[var(--maskan-primary)] text-white px-4 py-2 text-xs font-semibold"
          >
            {tr(lang, 'navAdminProps')}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5">
          <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'adminTotalUsers')}</p>
          <p className="font-display text-3xl font-bold tabular-nums mt-2">{state.users.length}</p>
        </div>
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5">
          <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'adminActiveProps')}</p>
          <p className="font-display text-3xl font-bold tabular-nums mt-2">
            {state.properties.length}
          </p>
        </div>
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5">
          <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'adminPendingVer')}</p>
          <p className="font-display text-3xl font-bold tabular-nums mt-2 text-[var(--maskan-warning)]">
            {pendingProps.length}
          </p>
        </div>
        <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-5">
          <p className="text-xs text-[var(--maskan-text-secondary)]">{tr(lang, 'adminTotalReqs')}</p>
          <p className="font-display text-3xl font-bold tabular-nums mt-2">
            {state.rentalRequests.length}
          </p>
        </div>
      </div>

      <div className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-4">
        <h2 className="font-display text-base font-bold">{tr(lang, 'popularLocs')}</h2>
        <div className="space-y-3">
          {CITIES.map((c) => {
            const count = state.properties.filter((p) => p.city === c).length;
            const pct = Math.round((count / Math.max(1, state.properties.length)) * 100);
            return (
              <div key={c} className="space-y-1">
                <div className="flex justify-between text-xs font-semibold tabular-nums">
                  <span>{localizeCity(c, lang)}</span>
                  <span>
                    {count} ({pct}%)
                  </span>
                </div>
                <div className="h-2 rounded-full bg-[var(--maskan-surface-muted)] overflow-hidden">
                  <div
                    className="h-full bg-[var(--maskan-primary)] rounded-full"
                    style={{ width: `${pct}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

interface AdminUsersViewProps {
  state: MaskanDatabaseState;
  currentAdmin: User;
  lang: Language;
  onToggleUserStatus: (userId: number) => void;
}

export const AdminUsersView: React.FC<AdminUsersViewProps> = ({
  state,
  currentAdmin,
  lang,
  onToggleUserStatus,
}) => {
  const [roleFilter, setRoleFilter] = useState<'all' | 'tenant' | 'host' | 'admin'>('all');
  const [search, setSearch] = useState('');

  const filtered = state.users.filter((u) => {
    if (roleFilter !== 'all' && u.role !== roleFilter) return false;
    if (search.trim()) {
      const q = search.toLowerCase();
      return u.fullName.toLowerCase().includes(q) || u.email.toLowerCase().includes(q);
    }
    return true;
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="font-display text-2xl font-bold">{tr(lang, 'navAdminUsers')}</h1>
        <div className="flex flex-wrap gap-2">
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={tr(lang, 'searchPlaceholder')}
            className="rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] px-3 py-2 text-xs"
          />
          <select
            value={roleFilter}
            onChange={(e) =>
              setRoleFilter(e.target.value as 'all' | 'tenant' | 'host' | 'admin')
            }
            className="rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] px-3 py-2 text-xs"
          >
            <option value="all">{tr(lang, 'all')}</option>
            <option value="tenant">{tr(lang, 'tenant')}</option>
            <option value="host">{tr(lang, 'host')}</option>
            <option value="admin">{tr(lang, 'admin')}</option>
          </select>
        </div>
      </div>

      <div className="overflow-x-auto rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)]">
        <table className="w-full text-start text-xs">
          <thead className="border-b border-[var(--maskan-border)] text-[var(--maskan-text-secondary)]">
            <tr>
              <th className="p-4 text-start font-semibold">{tr(lang, 'fullName')}</th>
              <th className="p-4 text-start font-semibold">{tr(lang, 'email')}</th>
              <th className="p-4 text-start font-semibold">{tr(lang, 'roleLabel')}</th>
              <th className="p-4 text-start font-semibold">Status</th>
              <th className="p-4 text-end font-semibold">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[var(--maskan-border)]">
            {filtered.map((u) => (
              <tr key={u.id}>
                <td className="p-4 font-semibold">{u.fullName}</td>
                <td className="p-4 text-[var(--maskan-text-secondary)]" dir="ltr">
                  {u.email}
                </td>
                <td className="p-4">
                  {tr(lang, u.role)} {u.subtype ? `· ${tr(lang, u.subtype)}` : ''}
                </td>
                <td
                  className={`p-4 font-semibold ${
                    u.status === 'active'
                      ? 'text-[var(--maskan-success)]'
                      : 'text-[var(--maskan-danger)]'
                  }`}
                >
                  {u.status}
                </td>
                <td className="p-4 text-end">
                  <button
                    type="button"
                    disabled={u.id === currentAdmin.id}
                    onClick={() => onToggleUserStatus(u.id)}
                    className="rounded-lg border border-[var(--maskan-border)] disabled:opacity-40 px-3 py-1.5 text-xs font-semibold hover:border-[var(--maskan-primary)]"
                  >
                    {u.status === 'active' ? tr(lang, 'deactivate') : tr(lang, 'activate')}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

interface AdminPropertiesViewProps {
  state: MaskanDatabaseState;
  lang: Language;
  onVerify: (propertyId: number) => void;
  onReject: (propertyId: number, reason: string) => void;
  onTogglePublication: (propertyId: number) => void;
}

export const AdminPropertiesView: React.FC<AdminPropertiesViewProps> = ({
  state,
  lang,
  onVerify,
  onReject,
  onTogglePublication,
}) => {
  const [filter, setFilter] = useState<'all' | 'pending' | 'verified' | 'rejected'>('all');
  const [rejectTarget, setRejectTarget] = useState<number | null>(null);
  const [rejectReason, setRejectReason] = useState('');

  const props = state.properties.filter((p) =>
    filter === 'all' ? true : p.verificationStatus === filter
  );

  const handleConfirmReject = (e: React.FormEvent) => {
    e.preventDefault();
    if (rejectTarget !== null && rejectReason.trim()) {
      onReject(rejectTarget, rejectReason);
      setRejectTarget(null);
      setRejectReason('');
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="font-display text-2xl font-bold">{tr(lang, 'navAdminProps')}</h1>
        <select
          value={filter}
          onChange={(e) =>
            setFilter(e.target.value as 'all' | 'pending' | 'verified' | 'rejected')
          }
          className="rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] px-3 py-2 text-xs font-medium"
        >
          <option value="all">{tr(lang, 'all')}</option>
          <option value="pending">{tr(lang, 'pending')}</option>
          <option value="verified">{tr(lang, 'verified')}</option>
          <option value="rejected">{tr(lang, 'rejected')}</option>
        </select>
      </div>

      <div className="space-y-4">
        {props.map((prop) => {
          const host = state.users.find((u) => u.id === prop.hostId);
          return (
            <div
              key={prop.id}
              className="rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] overflow-hidden grid grid-cols-1 md:grid-cols-12"
            >
              <div className="md:col-span-3">
                <PropertyVisual property={prop} lang={lang} className="h-44 md:h-full w-full" />
              </div>
              <div className="md:col-span-9 p-5 flex flex-col justify-between gap-3">
                <div>
                  <div className="flex flex-wrap items-center gap-x-2 text-xs font-semibold">
                    <span
                      className={
                        prop.verificationStatus === 'verified'
                          ? 'text-[var(--maskan-success)]'
                          : prop.verificationStatus === 'pending'
                          ? 'text-[var(--maskan-warning)]'
                          : 'text-[var(--maskan-danger)]'
                      }
                    >
                      {tr(lang, prop.verificationStatus)}
                    </span>
                    <span>·</span>
                    <span>{tr(lang, prop.publicationStatus)}</span>
                    <span>·</span>
                    <span>{tr(lang, prop.availabilityStatus)}</span>
                  </div>
                  <h3 className="font-display text-base font-bold mt-1">
                    {lang === 'ar' ? prop.titleAr : prop.title}
                  </h3>
                  <p className="text-xs text-[var(--maskan-text-secondary)] mt-0.5">
                    {host?.fullName} · {localizeCity(prop.city, lang)} ·{' '}
                    <span className="font-bold text-[var(--maskan-primary)] tabular-nums">
                      {formatEgp(prop.monthlyRent, lang)}
                    </span>
                  </p>
                  {prop.rejectionReason && (
                    <p className="mt-2 text-xs text-[var(--maskan-danger)]">
                      {prop.rejectionReason}
                    </p>
                  )}
                </div>

                <div className="flex flex-wrap items-center gap-2 pt-3 border-t border-[var(--maskan-border)]">
                  {prop.verificationStatus !== 'verified' && (
                    <button
                      type="button"
                      onClick={() => onVerify(prop.id)}
                      className="inline-flex items-center gap-1 rounded-xl bg-[var(--maskan-success)] text-white px-3.5 py-1.5 text-xs font-semibold"
                    >
                      <ShieldCheck className="h-3.5 w-3.5" />
                      <span>{tr(lang, 'verify')}</span>
                    </button>
                  )}
                  <button
                    type="button"
                    onClick={() => {
                      setRejectTarget(prop.id);
                      setRejectReason(prop.rejectionReason || '');
                    }}
                    className="inline-flex items-center gap-1 rounded-xl bg-[var(--maskan-danger)] text-white px-3.5 py-1.5 text-xs font-semibold"
                  >
                    <X className="h-3.5 w-3.5" />
                    <span>{tr(lang, 'reject')}</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => onTogglePublication(prop.id)}
                    className="rounded-xl border border-[var(--maskan-border)] px-3.5 py-1.5 text-xs font-semibold hover:border-[var(--maskan-primary)]"
                  >
                    {prop.publicationStatus === 'published'
                      ? tr(lang, 'unpublish')
                      : tr(lang, 'publishListing')}
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {rejectTarget !== null && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <form
            onSubmit={handleConfirmReject}
            className="w-full max-w-md rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-4 shadow-lg"
          >
            <h3 className="font-display text-lg font-bold">{tr(lang, 'reject')}</h3>
            <p className="text-xs text-[var(--maskan-text-secondary)]">
              {tr(lang, 'rejectReasonPrompt')}
            </p>
            <textarea
              rows={3}
              required
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] p-3 text-sm"
            />
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setRejectTarget(null)}
                className="rounded-xl border border-[var(--maskan-border)] px-4 py-2 text-xs font-semibold"
              >
                {tr(lang, 'close')}
              </button>
              <button
                type="submit"
                className="rounded-xl bg-[var(--maskan-danger)] text-white px-4 py-2 text-xs font-semibold"
              >
                {tr(lang, 'reject')}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
