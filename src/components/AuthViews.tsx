import React, { useState } from 'react';
import {
  Building2,
  Check,
  Eye,
  EyeOff,
  Globe,
  Home,
  Moon,
  ShieldCheck,
  Sparkles,
  Sun,
  UserCheck,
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
import { RegisterPayload } from '../services/maskanStore';
import {
  Language,
  PropertyType,
  TenantPreferences,
  TenantSubtype,
  ThemeMode,
  User,
} from '../types';

interface AuthShellProps {
  lang: Language;
  theme: ThemeMode;
  onToggleLang: () => void;
  onToggleTheme: () => void;
  children: React.ReactNode;
}

const AuthShell: React.FC<AuthShellProps> = ({
  lang,
  theme,
  onToggleLang,
  onToggleTheme,
  children,
}) => {
  return (
    <div className="min-h-screen bg-[var(--maskan-bg)] text-[var(--maskan-text)] flex flex-col">
      <header className="w-full max-w-6xl mx-auto px-4 sm:px-6 py-4 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="h-10 w-10 rounded-xl bg-[var(--maskan-primary)] text-white flex items-center justify-center shadow-sm shrink-0">
            <Home className="h-5 w-5" />
          </div>
          <div>
            <p className="font-display text-lg font-bold tracking-tight text-[var(--maskan-text)] leading-tight">
              {tr(lang, 'brandName')}
            </p>
            <p className="text-xs text-[var(--maskan-text-secondary)]">
              {tr(lang, 'brandSub')}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={onToggleLang}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface)] text-xs font-medium text-[var(--maskan-text)] hover:border-[var(--maskan-primary)] transition-colors whitespace-nowrap shrink-0"
          >
            <Globe className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
            <span>{tr(lang, 'switchLangBtn')}</span>
          </button>
          <button
            type="button"
            onClick={onToggleTheme}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface)] text-xs font-medium text-[var(--maskan-text)] hover:border-[var(--maskan-primary)] transition-colors whitespace-nowrap shrink-0"
          >
            {theme === 'light' ? (
              <Moon className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
            ) : (
              <Sun className="h-3.5 w-3.5 text-[var(--maskan-accent)]" />
            )}
            <span>{theme === 'light' ? tr(lang, 'darkMode') : tr(lang, 'lightMode')}</span>
          </button>
        </div>
      </header>

      <main className="flex-1 flex items-center justify-center px-4 sm:px-6 pb-10 pt-2">
        {children}
      </main>
    </div>
  );
};

interface LoginViewProps {
  lang: Language;
  theme: ThemeMode;
  rememberedEmail: string;
  onToggleLang: () => void;
  onToggleTheme: () => void;
  onLogin: (email: string, password: string, remember: boolean) => string | null;
  onDemoLogin: (role: 'tenant' | 'host' | 'admin') => void;
  onGoRegister: () => void;
}

export const LoginView: React.FC<LoginViewProps> = ({
  lang,
  theme,
  rememberedEmail,
  onToggleLang,
  onToggleTheme,
  onLogin,
  onDemoLogin,
  onGoRegister,
}) => {
  const [email, setEmail] = useState(rememberedEmail || 'tenant@maskan.demo');
  const [password, setPassword] = useState('Maskan2026!');
  const [showPw, setShowPw] = useState(false);
  const [remember, setRemember] = useState(Boolean(rememberedEmail));
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const err = onLogin(email, password, remember);
    setError(err);
  };

  return (
    <AuthShell
      lang={lang}
      theme={theme}
      onToggleLang={onToggleLang}
      onToggleTheme={onToggleTheme}
    >
      <div className="w-full max-w-5xl rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] shadow-sm overflow-hidden grid grid-cols-1 lg:grid-cols-12">
        <div className="lg:col-span-5 relative min-h-[260px] lg:min-h-[560px] flex flex-col justify-between p-6 sm:p-8 text-white">
          <img
            src="/src/assets/images/egypt_zamalek_studio_1796775572903.jpg"
            alt="Renovated Egyptian apartment in Zamalek"
            referrerPolicy="no-referrer"
            className="absolute inset-0 h-full w-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-[#261A13]/92 via-[#261A13]/55 to-[#261A13]/35" />

          <div className="relative z-10">
            <p className="text-xs font-semibold uppercase tracking-[0.08em] text-[#E9A66F]">
              Egypt · EGP · EN / AR
            </p>
            <h1 className="headline-balance font-display text-2xl sm:text-3xl font-bold mt-2 leading-snug">
              {tr(lang, 'slogan')}
            </h1>
          </div>

          <div className="relative z-10 space-y-4 mt-8">
            <p className="text-sm text-[#F5EBDD]/90 leading-relaxed">
              {tr(lang, 'loginHeroDesc')}
            </p>
            <div className="pt-3 border-t border-white/20 text-xs text-[#F5EBDD]/80">
              {tr(lang, 'sampleNotice')}
            </div>
          </div>
        </div>

        <div className="lg:col-span-7 p-6 sm:p-10 flex flex-col justify-center">
          <h2 className="font-display text-2xl font-bold text-[var(--maskan-text)]">
            {tr(lang, 'loginBtn')}
          </h2>
          <p className="text-sm text-[var(--maskan-text-secondary)] mt-1">
            {tr(lang, 'closing')}
          </p>

          {error && (
            <div className="mt-4 rounded-xl bg-[var(--maskan-danger)]/10 border border-[var(--maskan-danger)]/30 px-4 py-3 text-sm text-[var(--maskan-danger)]">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label className="block text-xs font-semibold text-[var(--maskan-text)] mb-1.5">
                {tr(lang, 'email')}
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                dir="ltr"
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm text-[var(--maskan-text)] focus:outline-none focus:border-[var(--maskan-primary)]"
                placeholder="tenant@maskan.demo"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-[var(--maskan-text)] mb-1.5">
                {tr(lang, 'password')}
              </label>
              <div className="relative flex items-center">
                <input
                  type={showPw ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  dir="ltr"
                  className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 pe-20 text-sm text-[var(--maskan-text)] focus:outline-none focus:border-[var(--maskan-primary)]"
                />
                <button
                  type="button"
                  onClick={() => setShowPw((v) => !v)}
                  className="absolute end-2.5 inline-flex items-center gap-1 px-2 py-1 text-xs font-medium text-[var(--maskan-text-secondary)] hover:text-[var(--maskan-primary)] whitespace-nowrap"
                >
                  {showPw ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                  <span>{showPw ? tr(lang, 'hide') : tr(lang, 'show')}</span>
                </button>
              </div>
            </div>

            <div className="flex items-center justify-between gap-2 text-xs">
              <label className="inline-flex items-center gap-2 text-[var(--maskan-text-secondary)] select-none">
                <input
                  type="checkbox"
                  checked={remember}
                  onChange={(e) => setRemember(e.target.checked)}
                  className="h-4 w-4 accent-[var(--maskan-primary)] rounded"
                />
                <span>{tr(lang, 'rememberMe')}</span>
              </label>
              <button
                type="button"
                onClick={onGoRegister}
                className="font-semibold text-[var(--maskan-primary)] hover:underline whitespace-nowrap"
              >
                {tr(lang, 'createAccount')}
              </button>
            </div>

            <button
              type="submit"
              className="w-full rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white font-semibold py-2.5 px-4 text-sm transition-colors"
            >
              {tr(lang, 'loginBtn')}
            </button>
          </form>

          <div className="mt-7 pt-6 border-t border-[var(--maskan-border)]">
            <div className="flex items-center justify-between gap-2 mb-3">
              <p className="text-xs font-semibold uppercase tracking-[0.06em] text-[var(--maskan-text-secondary)]">
                {tr(lang, 'demoAccess')}
              </p>
              <span className="text-[11px] text-[var(--maskan-text-secondary)]">
                {tr(lang, 'demoNotice')}
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
              <button
                type="button"
                onClick={() => onDemoLogin('tenant')}
                className="flex items-center justify-center gap-2 rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] hover:border-[var(--maskan-primary)] px-3 py-2.5 text-xs font-semibold text-[var(--maskan-text)] transition-colors whitespace-nowrap"
              >
                <UserCheck className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
                <span>{tr(lang, 'demoTenant')}</span>
              </button>
              <button
                type="button"
                onClick={() => onDemoLogin('host')}
                className="flex items-center justify-center gap-2 rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] hover:border-[var(--maskan-primary)] px-3 py-2.5 text-xs font-semibold text-[var(--maskan-text)] transition-colors whitespace-nowrap"
              >
                <Building2 className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
                <span>{tr(lang, 'demoHost')}</span>
              </button>
              <button
                type="button"
                onClick={() => onDemoLogin('admin')}
                className="flex items-center justify-center gap-2 rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] hover:border-[var(--maskan-primary)] px-3 py-2.5 text-xs font-semibold text-[var(--maskan-text)] transition-colors whitespace-nowrap"
              >
                <ShieldCheck className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
                <span>{tr(lang, 'demoAdmin')}</span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </AuthShell>
  );
};

interface RegisterViewProps {
  lang: Language;
  theme: ThemeMode;
  onToggleLang: () => void;
  onToggleTheme: () => void;
  onRegister: (payload: RegisterPayload) => string | null;
  onBackToLogin: () => void;
}

export const RegisterView: React.FC<RegisterViewProps> = ({
  lang,
  theme,
  onToggleLang,
  onToggleTheme,
  onRegister,
  onBackToLogin,
}) => {
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('+20 10');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [role, setRole] = useState<'tenant' | 'host'>('tenant');
  const [subtype, setSubtype] = useState<TenantSubtype>('student');
  const [university, setUniversity] = useState('Benha University');
  const [major, setMajor] = useState('');
  const [workplace, setWorkplace] = useState('');
  const [nationality, setNationality] = useState('Egyptian');
  const [preferredLanguage, setPreferredLanguage] = useState<Language>(lang);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const err = onRegister({
      fullName,
      email,
      phone,
      password,
      confirmPassword,
      role,
      subtype,
      university,
      major,
      workplace,
      nationality,
      preferredLanguage,
    });
    setError(err);
  };

  return (
    <AuthShell
      lang={lang}
      theme={theme}
      onToggleLang={onToggleLang}
      onToggleTheme={onToggleTheme}
    >
      <div className="w-full max-w-2xl rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 sm:p-8 shadow-sm">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="font-display text-2xl font-bold text-[var(--maskan-text)]">
              {tr(lang, 'createAccount')}
            </h1>
            <p className="text-sm text-[var(--maskan-text-secondary)] mt-1">
              {tr(lang, 'regSubtitle')}
            </p>
          </div>
          <button
            type="button"
            onClick={onBackToLogin}
            className="text-xs font-semibold text-[var(--maskan-primary)] hover:underline whitespace-nowrap shrink-0"
          >
            {tr(lang, 'backToLogin')}
          </button>
        </div>

        {error && (
          <div className="mt-4 rounded-xl bg-[var(--maskan-danger)]/10 border border-[var(--maskan-danger)]/30 px-4 py-3 text-sm text-[var(--maskan-danger)]">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'fullName')}</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm focus:outline-none focus:border-[var(--maskan-primary)]"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'phone')}</label>
              <input
                type="text"
                dir="ltr"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm focus:outline-none focus:border-[var(--maskan-primary)]"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'email')}</label>
              <input
                type="email"
                dir="ltr"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm focus:outline-none focus:border-[var(--maskan-primary)]"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'prefLang')}</label>
              <select
                value={preferredLanguage}
                onChange={(e) => setPreferredLanguage(e.target.value as Language)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm focus:outline-none focus:border-[var(--maskan-primary)]"
              >
                <option value="en">English</option>
                <option value="ar">العربية</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-2">{tr(lang, 'roleLabel')}</label>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => setRole('tenant')}
                className={`rounded-xl border px-4 py-3 text-start text-xs font-semibold transition-colors ${
                  role === 'tenant'
                    ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/10 text-[var(--maskan-primary)]'
                    : 'border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] text-[var(--maskan-text)]'
                }`}
              >
                {tr(lang, 'tenantRoleDesc')}
              </button>
              <button
                type="button"
                onClick={() => setRole('host')}
                className={`rounded-xl border px-4 py-3 text-start text-xs font-semibold transition-colors ${
                  role === 'host'
                    ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/10 text-[var(--maskan-primary)]'
                    : 'border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] text-[var(--maskan-text)]'
                }`}
              >
                {tr(lang, 'hostRoleDesc')}
              </button>
            </div>
          </div>

          {role === 'tenant' && (
            <div className="space-y-4 pt-2 border-t border-[var(--maskan-border)]">
              <div>
                <label className="block text-xs font-semibold mb-2">
                  {tr(lang, 'tenantTypeLabel')}
                </label>
                <div className="grid grid-cols-3 gap-2">
                  {(['student', 'worker', 'foreign_guest'] as TenantSubtype[]).map((st) => (
                    <button
                      key={st}
                      type="button"
                      onClick={() => setSubtype(st)}
                      className={`rounded-xl border px-3 py-2 text-xs font-semibold transition-colors ${
                        subtype === st
                          ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)] text-white'
                          : 'border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] text-[var(--maskan-text)]'
                      }`}
                    >
                      {tr(lang, st)}
                    </button>
                  ))}
                </div>
              </div>

              {subtype === 'student' && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-semibold mb-1.5">
                      {tr(lang, 'university')}
                    </label>
                    <input
                      type="text"
                      value={university}
                      onChange={(e) => setUniversity(e.target.value)}
                      className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold mb-1.5">
                      {tr(lang, 'major')}
                    </label>
                    <input
                      type="text"
                      value={major}
                      onChange={(e) => setMajor(e.target.value)}
                      className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
                    />
                  </div>
                </div>
              )}

              {subtype === 'worker' && (
                <div>
                  <label className="block text-xs font-semibold mb-1.5">
                    {tr(lang, 'workplace')}
                  </label>
                  <input
                    type="text"
                    value={workplace}
                    onChange={(e) => setWorkplace(e.target.value)}
                    className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
                  />
                </div>
              )}

              {subtype === 'foreign_guest' && (
                <div>
                  <label className="block text-xs font-semibold mb-1.5">
                    {tr(lang, 'nationality')}
                  </label>
                  <input
                    type="text"
                    value={nationality}
                    onChange={(e) => setNationality(e.target.value)}
                    className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2 text-sm"
                  />
                </div>
              )}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2 border-t border-[var(--maskan-border)]">
            <div>
              <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'password')}</label>
              <input
                type="password"
                dir="ltr"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1.5">
                {tr(lang, 'confirmPassword')}
              </label>
              <input
                type="password"
                dir="ltr"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm"
              />
            </div>
          </div>

          <button
            type="submit"
            className="w-full rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white font-semibold py-2.5 px-4 text-sm transition-colors"
          >
            {tr(lang, 'createAccount')}
          </button>
        </form>
      </div>
    </AuthShell>
  );
};

interface OnboardingViewProps {
  lang: Language;
  user: User;
  prefs: TenantPreferences;
  onSave: (updated: TenantPreferences) => void;
  onSkip: () => void;
}

export const OnboardingView: React.FC<OnboardingViewProps> = ({
  lang,
  user,
  prefs,
  onSave,
  onSkip,
}) => {
  const [city, setCity] = useState(prefs.preferredCity || 'Benha');
  const [neighborhood, setNeighborhood] = useState(prefs.preferredNeighborhood || 'Any');
  const [minBudget, setMinBudget] = useState(String(prefs.minBudget || 1800));
  const [maxBudget, setMaxBudget] = useState(String(prefs.maxBudget || 4500));
  const [selectedTypes, setSelectedTypes] = useState<PropertyType[]>(prefs.propertyTypes || []);
  const [furnishing, setFurnishing] = useState<'furnished' | 'unfurnished' | 'any'>(
    prefs.furnishing || 'furnished'
  );
  const [stayDuration, setStayDuration] = useState(prefs.stayDuration || STAY_DURATIONS[2]);
  const [distancePreference, setDistancePreference] = useState(
    prefs.distancePreference || DISTANCE_PREFERENCES[1]
  );
  const [facilities, setFacilities] = useState<string[]>(prefs.facilities || []);

  const neighborhoods = city === 'Any' ? [] : NEIGHBORHOODS_BY_CITY[city] ?? [];

  const toggleType = (t: PropertyType) => {
    setSelectedTypes((prev) =>
      prev.includes(t) ? prev.filter((item) => item !== t) : [...prev, t]
    );
  };

  const toggleFacility = (f: string) => {
    setFacilities((prev) =>
      prev.includes(f) ? prev.filter((item) => item !== f) : [...prev, f]
    );
  };

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    onSave({
      ...prefs,
      userId: user.id,
      preferredCity: city,
      preferredNeighborhood: neighborhood,
      minBudget: Math.max(500, Number(minBudget) || 1500),
      maxBudget: Math.max(1000, Number(maxBudget) || 5000),
      propertyTypes: selectedTypes,
      furnishing,
      stayDuration,
      distancePreference,
      facilities,
      onboardingCompleted: true,
    });
  };

  return (
    <div className="max-w-3xl mx-auto rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 sm:p-8 shadow-sm">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.06em] text-[var(--maskan-primary)]">
            <Sparkles className="h-3.5 w-3.5" />
            <span>{tr(lang, 'navPreferences')}</span>
          </p>
          <h1 className="font-display text-2xl font-bold mt-1 text-[var(--maskan-text)]">
            {tr(lang, 'onbTitle')}
          </h1>
          <p className="text-sm text-[var(--maskan-text-secondary)] mt-1">
            {tr(lang, 'onbSub')}
          </p>
        </div>
        <button
          type="button"
          onClick={onSkip}
          className="text-xs font-semibold text-[var(--maskan-text-secondary)] hover:text-[var(--maskan-primary)] whitespace-nowrap shrink-0"
        >
          {tr(lang, 'skipNow')}
        </button>
      </div>

      <form onSubmit={handleSave} className="mt-6 space-y-5">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'city')}</label>
            <select
              value={city}
              onChange={(e) => {
                setCity(e.target.value);
                setNeighborhood('Any');
              }}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm"
            >
              <option value="Any">{tr(lang, 'any')}</option>
              {CITIES.map((c) => (
                <option key={c} value={c}>
                  {localizeCity(c, lang)}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'neighborhood')}</label>
            <select
              value={neighborhood}
              onChange={(e) => setNeighborhood(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm"
            >
              <option value="Any">{tr(lang, 'any')}</option>
              {neighborhoods.map((n) => (
                <option key={n} value={n}>
                  {n}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'minBudget')}</label>
            <input
              type="number"
              dir="ltr"
              value={minBudget}
              onChange={(e) => setMinBudget(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm tabular-nums"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'maxBudget')}</label>
            <input
              type="number"
              dir="ltr"
              value={maxBudget}
              onChange={(e) => setMaxBudget(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm tabular-nums"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-2">{tr(lang, 'propType')}</label>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {PROPERTY_TYPES.map((t) => {
              const active = selectedTypes.includes(t);
              return (
                <button
                  key={t}
                  type="button"
                  onClick={() => toggleType(t)}
                  className={`flex items-center justify-between rounded-xl border px-3 py-2 text-xs font-medium transition-colors ${
                    active
                      ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)] font-semibold'
                      : 'border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] text-[var(--maskan-text)]'
                  }`}
                >
                  <span>{localizeType(t, lang)}</span>
                  {active && <Check className="h-3.5 w-3.5 shrink-0" />}
                </button>
              );
            })}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'furnishing')}</label>
            <select
              value={furnishing}
              onChange={(e) =>
                setFurnishing(e.target.value as 'furnished' | 'unfurnished' | 'any')
              }
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm"
            >
              <option value="any">{tr(lang, 'any')}</option>
              <option value="furnished">{tr(lang, 'furnished')}</option>
              <option value="unfurnished">{tr(lang, 'unfurnished')}</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'stayDur')}</label>
            <select
              value={stayDuration}
              onChange={(e) => setStayDuration(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm"
            >
              {STAY_DURATIONS.map((d) => (
                <option key={d} value={d}>
                  {localizeDuration(d, lang)}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">{tr(lang, 'distPref')}</label>
            <select
              value={distancePreference}
              onChange={(e) => setDistancePreference(e.target.value)}
              className="w-full rounded-xl border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-3.5 py-2.5 text-sm"
            >
              {DISTANCE_PREFERENCES.map((d) => (
                <option key={d} value={d}>
                  {localizeDistance(d, lang)}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-2">{tr(lang, 'facilities')}</label>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
            {FACILITIES_LIST.map((fac) => {
              const active = facilities.includes(fac);
              return (
                <button
                  key={fac}
                  type="button"
                  onClick={() => toggleFacility(fac)}
                  className={`rounded-xl border px-3 py-2 text-start text-xs font-medium transition-colors ${
                    active
                      ? 'border-[var(--maskan-primary)] bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)] font-semibold'
                      : 'border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] text-[var(--maskan-text)]'
                  }`}
                >
                  {localizeFacility(fac, lang)}
                </button>
              );
            })}
          </div>
        </div>

        <div className="flex items-center justify-end gap-3 pt-2">
          <button
            type="button"
            onClick={onSkip}
            className="rounded-xl border border-[var(--maskan-border)] px-4 py-2.5 text-sm font-medium text-[var(--maskan-text-secondary)] hover:text-[var(--maskan-text)]"
          >
            {tr(lang, 'skipNow')}
          </button>
          <button
            type="submit"
            className="rounded-xl bg-[var(--maskan-primary)] hover:bg-[var(--maskan-primary-hover)] text-white font-semibold px-5 py-2.5 text-sm transition-colors"
          >
            {tr(lang, 'saveExplore')}
          </button>
        </div>
      </form>
    </div>
  );
};
