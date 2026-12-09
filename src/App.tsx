import React, { useEffect, useMemo, useState } from 'react';
import {
  Bell,
  Bookmark,
  Building2,
  ClipboardList,
  GitCompare,
  Globe,
  Home,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  PlusSquare,
  RotateCcw,
  Search,
  Settings,
  ShieldCheck,
  Sliders,
  Sun,
  Users,
  X,
} from 'lucide-react';
import { LoginView, OnboardingView, RegisterView } from './components/AuthViews';
import {
  AdminDashboardView,
  AdminPropertiesView,
  AdminUsersView,
  HostDashboardView,
  HostManagePropertiesView,
  HostPropertyFormView,
  HostRequestsView,
} from './components/HostAdminViews';
import {
  CompareView,
  FavoritesView,
  FindHomeView,
  ProfileSettingsView,
  PropertyDetailsView,
  TenantHomeView,
  TenantRequestsView,
} from './components/TenantViews';
import { tr } from './i18n';
import {
  HostPropertyDraft,
  RegisterPayload,
  authenticateUser,
  cancelRentalRequest,
  defaultFilters,
  deleteHostProperty,
  loadState,
  loadUiPrefs,
  markNotificationsRead,
  registerUser,
  rejectProperty,
  resetDemoData,
  respondToRentalRequest,
  saveHostProperty,
  saveState,
  saveUiPrefs,
  sendHostMessage,
  submitRentalRequest,
  toggleFavorite,
  togglePropertyAvailability,
  togglePropertyPublication,
  toggleUserStatus,
  verifyProperty,
} from './services/maskanStore';
import {
  FilterState,
  Language,
  MaskanDatabaseState,
  Property,
  TenantPreferences,
  ThemeMode,
  User,
  ViewKey,
} from './types';

export default function App() {
  const initialPrefs = useMemo(() => loadUiPrefs(), []);
  const [state, setState] = useState<MaskanDatabaseState>(() => loadState());
  const [lang, setLang] = useState<Language>(initialPrefs.lang);
  const [theme, setTheme] = useState<ThemeMode>(initialPrefs.theme);
  const [rememberedEmail, setRememberedEmail] = useState<string>(
    initialPrefs.rememberedEmail
  );

  const [currentUserId, setCurrentUserId] = useState<number | null>(null);
  const [view, setView] = useState<ViewKey>('login');
  const [previousView, setPreviousView] = useState<ViewKey>('tenant_home');
  const [selectedPropertyId, setSelectedPropertyId] = useState<number>(1);
  const [editingProperty, setEditingProperty] = useState<Property | null>(null);
  const [filters, setFilters] = useState<FilterState>(() => defaultFilters());
  const [compareIds, setCompareIds] = useState<number[]>([1, 4]);

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [showNotifModal, setShowNotifModal] = useState(false);
  const [showResetModal, setShowResetModal] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  const currentUser: User | null = useMemo(
    () => state.users.find((u) => u.id === currentUserId) ?? null,
    [state.users, currentUserId]
  );

  useEffect(() => {
    const html = document.documentElement;
    html.lang = lang;
    html.dir = lang === 'ar' ? 'rtl' : 'ltr';
    if (theme === 'dark') {
      html.classList.add('dark');
    } else {
      html.classList.remove('dark');
    }
    saveUiPrefs({ lang, theme, rememberedEmail });
  }, [lang, theme, rememberedEmail]);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 3200);
    return () => window.clearTimeout(timer);
  }, [toast]);

  const showToast = (msg: string) => setToast(msg);

  const navigate = (nextView: ViewKey) => {
    setPreviousView(view);
    setView(nextView);
    setMobileMenuOpen(false);
  };

  const handleToggleLang = () => setLang((prev) => (prev === 'en' ? 'ar' : 'en'));
  const handleToggleTheme = () =>
    setTheme((prev) => (prev === 'light' ? 'dark' : 'light'));

  const enterForUser = (user: User, dbState: MaskanDatabaseState) => {
    setCurrentUserId(user.id);
    if (user.role === 'tenant') {
      const prefs = dbState.preferences[user.id];
      setView(prefs && !prefs.onboardingCompleted ? 'tenant_onboarding' : 'tenant_home');
    } else if (user.role === 'host') {
      setView('host_dashboard');
    } else {
      setView('admin_dashboard');
    }
  };

  const handleLogin = (
    email: string,
    password: string,
    remember: boolean
  ): string | null => {
    const res = authenticateUser(state, email, password, lang);
    if (!res.ok) return res.error;
    setRememberedEmail(remember ? email.trim() : '');
    enterForUser(res.user, state);
    return null;
  };

  const handleDemoLogin = (role: 'tenant' | 'host' | 'admin') => {
    const emailMap = {
      tenant: 'tenant@maskan.demo',
      host: 'host@maskan.demo',
      admin: 'admin@maskan.demo',
    };
    const found = state.users.find((u) => u.email === emailMap[role]);
    if (!found) return;
    if (found.status !== 'active') {
      showToast(
        lang === 'ar'
          ? 'تم إيقاف الحساب التجريبي؛ استخدم إعادة ضبط البيانات لاستعادته.'
          : 'Demo account is inactive. Use Reset Demo Data if needed.'
      );
      return;
    }
    enterForUser(found, state);
  };

  const handleRegister = (payload: RegisterPayload): string | null => {
    const res = registerUser(state, payload, lang);
    if (!res.ok) return res.error;
    setState(res.state);
    setLang(payload.preferredLanguage);
    enterForUser(res.user, res.state);
    return null;
  };

  const handleLogout = () => {
    setCurrentUserId(null);
    setView('login');
    setMobileMenuOpen(false);
  };

  const handleResetDemo = () => {
    const fresh = resetDemoData();
    setState(fresh);
    setCompareIds([1, 4]);
    setFilters(defaultFilters());
    setShowResetModal(false);
    if (currentUserId !== null) {
      const restored = fresh.users.find((u) => u.id === currentUserId);
      if (!restored) {
        setCurrentUserId(null);
        setView('login');
      }
    }
    showToast(
      lang === 'ar' ? 'تمت استعادة البيانات التجريبية.' : 'Demo data restored.'
    );
  };

  const favoriteIds = useMemo(() => {
    if (!currentUser) return new Set<number>();
    return new Set(
      state.favorites
        .filter((f) => f.userId === currentUser.id)
        .map((f) => f.propertyId)
    );
  }, [state.favorites, currentUser]);

  const userNotifs = useMemo(() => {
    if (!currentUser) return [];
    return state.notifications.filter((n) => n.userId === currentUser.id);
  }, [state.notifications, currentUser]);

  const unreadCount = userNotifs.filter((n) => !n.isRead).length;

  const handleOpenDetails = (id: number) => {
    setSelectedPropertyId(id);
    navigate('property_details');
  };

  const handleToggleFavorite = (propertyId: number) => {
    if (!currentUser) return;
    const next = toggleFavorite(state, currentUser.id, propertyId);
    setState(next);
  };

  const handleToggleCompare = (propertyId: number) => {
    setCompareIds((prev) => {
      if (prev.includes(propertyId)) return prev.filter((id) => id !== propertyId);
      if (prev.length >= 4) {
        showToast(
          lang === 'ar'
            ? 'الحد الأقصى للمقارنة ٤ عقارات فقط.'
            : 'You can compare up to 4 properties at once.'
        );
        return prev;
      }
      return [...prev, propertyId];
    });
  };

  if (!currentUser || view === 'login') {
    return (
      <LoginView
        lang={lang}
        theme={theme}
        rememberedEmail={rememberedEmail}
        onToggleLang={handleToggleLang}
        onToggleTheme={handleToggleTheme}
        onLogin={handleLogin}
        onDemoLogin={handleDemoLogin}
        onGoRegister={() => setView('register')}
      />
    );
  }

  if (view === 'register') {
    return (
      <RegisterView
        lang={lang}
        theme={theme}
        onToggleLang={handleToggleLang}
        onToggleTheme={handleToggleTheme}
        onRegister={handleRegister}
        onBackToLogin={() => setView('login')}
      />
    );
  }

  const tenantPrefs: TenantPreferences | undefined =
    state.preferences[currentUser.id];

  const navItems: Array<{
    key: ViewKey;
    label: string;
    icon: React.ReactNode;
    badge?: number;
  }> =
    currentUser.role === 'tenant'
      ? [
          {
            key: 'tenant_home',
            label: tr(lang, 'navHome'),
            icon: <Home className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'find_home',
            label: tr(lang, 'navFind'),
            icon: <Search className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'compare',
            label: tr(lang, 'navCompare'),
            icon: <GitCompare className="h-4 w-4 shrink-0" />,
            badge: compareIds.length,
          },
          {
            key: 'favorites',
            label: tr(lang, 'navFavorites'),
            icon: <Bookmark className="h-4 w-4 shrink-0" />,
            badge: favoriteIds.size,
          },
          {
            key: 'tenant_requests',
            label: tr(lang, 'navRequests'),
            icon: <ClipboardList className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'tenant_onboarding',
            label: tr(lang, 'navPreferences'),
            icon: <Sliders className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'profile',
            label: tr(lang, 'navProfile'),
            icon: <Settings className="h-4 w-4 shrink-0" />,
          },
        ]
      : currentUser.role === 'host'
      ? [
          {
            key: 'host_dashboard',
            label: tr(lang, 'navHostDash'),
            icon: <LayoutDashboard className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'host_add_property',
            label: tr(lang, 'navHostAdd'),
            icon: <PlusSquare className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'host_manage_properties',
            label: tr(lang, 'navHostManage'),
            icon: <Building2 className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'host_requests',
            label: tr(lang, 'navHostRequests'),
            icon: <ClipboardList className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'profile',
            label: tr(lang, 'navProfile'),
            icon: <Settings className="h-4 w-4 shrink-0" />,
          },
        ]
      : [
          {
            key: 'admin_dashboard',
            label: tr(lang, 'navAdminDash'),
            icon: <LayoutDashboard className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'admin_users',
            label: tr(lang, 'navAdminUsers'),
            icon: <Users className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'admin_properties',
            label: tr(lang, 'navAdminProps'),
            icon: <ShieldCheck className="h-4 w-4 shrink-0" />,
          },
          {
            key: 'profile',
            label: tr(lang, 'navProfile'),
            icon: <Settings className="h-4 w-4 shrink-0" />,
          },
        ];

  const handleQuickSearch = (patch: Partial<FilterState>) => {
    setFilters({ ...defaultFilters(), ...patch });
    navigate('find_home');
  };

  const handleSavePrefs = (updated: TenantPreferences) => {
    const next: MaskanDatabaseState = {
      ...state,
      preferences: { ...state.preferences, [currentUser.id]: updated },
    };
    saveState(next);
    setState(next);
    navigate('tenant_home');
    showToast(
      lang === 'ar'
        ? 'تم تحديث تفضيلات السكن بنجاح.'
        : 'Housing preferences saved.'
    );
  };

  const handleSubmitRentalRequest = (
    propertyId: number,
    moveInDate: string,
    stayDuration: string,
    message: string
  ): string | null => {
    const res = submitRentalRequest(
      state,
      currentUser.id,
      propertyId,
      moveInDate,
      stayDuration,
      message,
      lang
    );
    if (!res.ok) return res.error;
    setState(res.state);
    showToast(
      lang === 'ar'
        ? 'تم إرسال طلب الإيجار إلى المضيف.'
        : 'Rental request sent to the host.'
    );
    return null;
  };

  const handleSaveHostProperty = (draft: HostPropertyDraft): string | null => {
    const res = saveHostProperty(state, currentUser.id, draft, lang);
    if (!res.ok) return res.error;
    setState(res.state);
    setEditingProperty(null);
    navigate('host_manage_properties');
    showToast(
      lang === 'ar' ? 'تم حفظ بيانات العقار.' : 'Property listing saved.'
    );
    return null;
  };

  const handleSaveProfile = (patch: Partial<User>) => {
    const next: MaskanDatabaseState = {
      ...state,
      users: state.users.map((u) =>
        u.id === currentUser.id ? { ...u, ...patch } : u
      ),
    };
    saveState(next);
    setState(next);
    showToast(
      lang === 'ar' ? 'تم تحديث الملف الشخصي.' : 'Profile updated.'
    );
  };

  const handleChangePassword = (
    currentPw: string,
    newPw: string
  ): string | null => {
    if (currentPw !== currentUser.password) {
      return lang === 'ar'
        ? 'كلمة المرور الحالية غير صحيحة.'
        : 'Current password is incorrect.';
    }
    if (newPw.length < 6) {
      return lang === 'ar'
        ? 'يجب ألا تقل كلمة المرور الجديدة عن ٦ أحرف.'
        : 'New password must be at least 6 characters.';
    }
    const next: MaskanDatabaseState = {
      ...state,
      users: state.users.map((u) =>
        u.id === currentUser.id ? { ...u, password: newPw } : u
      ),
    };
    saveState(next);
    setState(next);
    showToast(
      lang === 'ar' ? 'تم تغيير كلمة المرور.' : 'Password changed.'
    );
    return null;
  };

  return (
    <div className="min-h-screen bg-[var(--maskan-bg)] text-[var(--maskan-text)] flex flex-col">
      <header className="sticky top-0 z-30 border-b border-[var(--maskan-border)] bg-[var(--maskan-surface)]/95 backdrop-blur">
        <div className="max-w-[1440px] mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileMenuOpen((v) => !v)}
              aria-label="Menu"
              className="lg:hidden p-2 rounded-lg border border-[var(--maskan-border)]"
            >
              {mobileMenuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </button>
            <button
              type="button"
              onClick={() =>
                navigate(
                  currentUser.role === 'tenant'
                    ? 'tenant_home'
                    : currentUser.role === 'host'
                    ? 'host_dashboard'
                    : 'admin_dashboard'
                )
              }
              className="flex items-center gap-2.5 text-start"
            >
              <div className="h-9 w-9 rounded-xl bg-[var(--maskan-primary)] text-white flex items-center justify-center shrink-0">
                <Home className="h-4 w-4" />
              </div>
              <div className="hidden sm:block">
                <p className="font-display text-base font-bold leading-tight">
                  {tr(lang, 'brandName')}
                </p>
                <p className="text-[11px] text-[var(--maskan-text-secondary)]">
                  {tr(lang, 'brandSub')}
                </p>
              </div>
            </button>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={handleToggleLang}
              className="inline-flex items-center gap-1.5 rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-1.5 text-xs font-medium hover:border-[var(--maskan-primary)] whitespace-nowrap shrink-0"
            >
              <Globe className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
              <span className="hidden sm:inline">{tr(lang, 'switchLangBtn')}</span>
              <span className="sm:hidden">{lang === 'en' ? 'AR' : 'EN'}</span>
            </button>

            <button
              type="button"
              onClick={handleToggleTheme}
              aria-label="Theme"
              className="inline-flex items-center gap-1.5 rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-1.5 text-xs font-medium hover:border-[var(--maskan-primary)] whitespace-nowrap shrink-0"
            >
              {theme === 'light' ? (
                <Moon className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
              ) : (
                <Sun className="h-3.5 w-3.5 text-[var(--maskan-accent)]" />
              )}
              <span className="hidden md:inline">
                {theme === 'light' ? tr(lang, 'darkMode') : tr(lang, 'lightMode')}
              </span>
            </button>

            <button
              type="button"
              onClick={() => {
                setShowNotifModal(true);
                if (unreadCount > 0) {
                  setState(markNotificationsRead(state, currentUser.id));
                }
              }}
              aria-label={tr(lang, 'notifications')}
              className="relative inline-flex items-center gap-1 rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-1.5 text-xs font-medium hover:border-[var(--maskan-primary)] whitespace-nowrap shrink-0"
            >
              <Bell className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
              {unreadCount > 0 && (
                <span className="font-mono text-[11px] font-bold text-[var(--maskan-primary)] tabular-nums">
                  {unreadCount}
                </span>
              )}
            </button>

            <button
              type="button"
              onClick={() => setShowResetModal(true)}
              className="hidden sm:inline-flex items-center gap-1.5 rounded-lg border border-[var(--maskan-border)] bg-[var(--maskan-surface-muted)] px-2.5 py-1.5 text-xs font-medium hover:border-[var(--maskan-primary)] whitespace-nowrap shrink-0"
            >
              <RotateCcw className="h-3.5 w-3.5 text-[var(--maskan-primary)]" />
              <span>{tr(lang, 'resetDemo')}</span>
            </button>

            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 rounded-lg bg-[var(--maskan-primary)]/12 text-[var(--maskan-primary)] hover:bg-[var(--maskan-primary)] hover:text-white px-3 py-1.5 text-xs font-semibold transition-colors whitespace-nowrap shrink-0"
            >
              <LogOut className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">{tr(lang, 'logout')}</span>
            </button>
          </div>
        </div>
      </header>

      <div className="flex-1 max-w-[1440px] w-full mx-auto px-4 sm:px-6 py-6 grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <aside
          className={`lg:col-span-3 xl:col-span-2 rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-3 space-y-1 lg:sticky lg:top-22 ${
            mobileMenuOpen ? 'block' : 'hidden lg:block'
          }`}
        >
          <div className="px-3 py-2.5 mb-2 border-b border-[var(--maskan-border)]">
            <p className="text-xs font-bold truncate">{currentUser.fullName}</p>
            <p className="text-[11px] text-[var(--maskan-text-secondary)]">
              {tr(lang, currentUser.role)}
              {currentUser.subtype ? ` · ${tr(lang, currentUser.subtype)}` : ''}
            </p>
          </div>

          {navItems.map((item) => {
            const active = view === item.key;
            return (
              <button
                key={item.key}
                type="button"
                onClick={() => {
                  if (item.key === 'host_add_property') setEditingProperty(null);
                  navigate(item.key);
                }}
                className={`w-full flex items-center justify-between gap-2 rounded-xl px-3 py-2.5 text-xs font-semibold transition-colors ${
                  active
                    ? 'bg-[var(--maskan-primary)] text-white'
                    : 'text-[var(--maskan-text)] hover:bg-[var(--maskan-surface-muted)]'
                }`}
              >
                <span className="flex items-center gap-2.5 truncate">
                  {item.icon}
                  <span className="truncate">{item.label}</span>
                </span>
                {typeof item.badge === 'number' && item.badge > 0 && (
                  <span className="font-mono text-[11px] tabular-nums opacity-85">
                    {item.badge}
                  </span>
                )}
              </button>
            );
          })}

          <button
            type="button"
            onClick={() => setShowResetModal(true)}
            className="sm:hidden w-full flex items-center gap-2.5 rounded-xl px-3 py-2.5 text-xs font-semibold text-[var(--maskan-text-secondary)] hover:bg-[var(--maskan-surface-muted)]"
          >
            <RotateCcw className="h-4 w-4 shrink-0" />
            <span>{tr(lang, 'resetDemo')}</span>
          </button>
        </aside>

        <main className="lg:col-span-9 xl:col-span-10 min-w-0">
          {view === 'tenant_onboarding' && tenantPrefs && (
            <OnboardingView
              lang={lang}
              user={currentUser}
              prefs={tenantPrefs}
              onSave={handleSavePrefs}
              onSkip={() => navigate('tenant_home')}
            />
          )}

          {view === 'tenant_home' && (
            <TenantHomeView
              state={state}
              user={currentUser}
              prefs={tenantPrefs}
              lang={lang}
              favoriteIds={favoriteIds}
              compareIds={compareIds}
              onQuickSearch={handleQuickSearch}
              onOpenDetails={handleOpenDetails}
              onToggleFavorite={handleToggleFavorite}
              onToggleCompare={handleToggleCompare}
              onGoFind={() => navigate('find_home')}
            />
          )}

          {view === 'find_home' && (
            <FindHomeView
              state={state}
              prefs={tenantPrefs}
              lang={lang}
              filters={filters}
              favoriteIds={favoriteIds}
              compareIds={compareIds}
              onChangeFilters={setFilters}
              onResetFilters={() => setFilters(defaultFilters())}
              onOpenDetails={handleOpenDetails}
              onToggleFavorite={handleToggleFavorite}
              onToggleCompare={handleToggleCompare}
            />
          )}

          {view === 'property_details' && (
            <PropertyDetailsView
              state={state}
              propertyId={selectedPropertyId}
              user={currentUser}
              prefs={tenantPrefs}
              lang={lang}
              isFavorited={favoriteIds.has(selectedPropertyId)}
              isCompared={compareIds.includes(selectedPropertyId)}
              onBack={() =>
                navigate(
                  previousView === 'property_details' ? 'find_home' : previousView
                )
              }
              onToggleFavorite={handleToggleFavorite}
              onToggleCompare={handleToggleCompare}
              onSubmitRentalRequest={handleSubmitRentalRequest}
              onSendHostMessage={(propId, message) => {
                setState(sendHostMessage(state, currentUser.id, propId, message));
                showToast(
                  lang === 'ar'
                    ? 'تم إرسال رسالتك إلى المضيف.'
                    : 'Message sent to the host.'
                );
              }}
            />
          )}

          {view === 'compare' && (
            <CompareView
              state={state}
              prefs={tenantPrefs}
              lang={lang}
              compareIds={compareIds}
              onToggleCompare={handleToggleCompare}
              onClearCompare={() => setCompareIds([])}
              onOpenDetails={handleOpenDetails}
            />
          )}

          {view === 'favorites' && (
            <FavoritesView
              state={state}
              prefs={tenantPrefs}
              lang={lang}
              favoriteIds={favoriteIds}
              compareIds={compareIds}
              onOpenDetails={handleOpenDetails}
              onToggleFavorite={handleToggleFavorite}
              onToggleCompare={handleToggleCompare}
            />
          )}

          {view === 'tenant_requests' && (
            <TenantRequestsView
              state={state}
              user={currentUser}
              lang={lang}
              onOpenDetails={handleOpenDetails}
              onCancelRequest={(requestId) => {
                setState(cancelRentalRequest(state, currentUser.id, requestId));
                showToast(
                  lang === 'ar' ? 'تم إلغاء طلب الإيجار.' : 'Rental request cancelled.'
                );
              }}
            />
          )}

          {view === 'profile' && (
            <ProfileSettingsView
              user={currentUser}
              lang={lang}
              onSaveProfile={handleSaveProfile}
              onChangePassword={handleChangePassword}
            />
          )}

          {view === 'host_dashboard' && (
            <HostDashboardView
              state={state}
              user={currentUser}
              lang={lang}
              onAddProperty={() => {
                setEditingProperty(null);
                navigate('host_add_property');
              }}
              onManageProperties={() => navigate('host_manage_properties')}
              onManageRequests={() => navigate('host_requests')}
            />
          )}

          {view === 'host_add_property' && (
            <HostPropertyFormView
              lang={lang}
              editingProperty={editingProperty}
              onSubmit={handleSaveHostProperty}
              onCancel={() => {
                setEditingProperty(null);
                navigate('host_manage_properties');
              }}
            />
          )}

          {view === 'host_manage_properties' && (
            <HostManagePropertiesView
              state={state}
              user={currentUser}
              lang={lang}
              onAddProperty={() => {
                setEditingProperty(null);
                navigate('host_add_property');
              }}
              onEditProperty={(prop) => {
                setEditingProperty(prop);
                navigate('host_add_property');
              }}
              onToggleAvailability={(propId) => {
                setState(togglePropertyAvailability(state, currentUser.id, propId));
                showToast(
                  lang === 'ar'
                    ? 'تم تحديث حالة توفر العقار.'
                    : 'Property availability updated.'
                );
              }}
              onDeleteProperty={(propId) => {
                setState(deleteHostProperty(state, currentUser.id, propId));
                showToast(
                  lang === 'ar' ? 'تم حذف العقار.' : 'Property listing deleted.'
                );
              }}
            />
          )}

          {view === 'host_requests' && (
            <HostRequestsView
              state={state}
              user={currentUser}
              lang={lang}
              onRespond={(reqId, decision) => {
                setState(respondToRentalRequest(state, currentUser, reqId, decision));
                showToast(
                  decision === 'accepted'
                    ? lang === 'ar'
                      ? 'تم قبول الطلب.'
                      : 'Request accepted.'
                    : lang === 'ar'
                    ? 'تم رفض الطلب.'
                    : 'Request rejected.'
                );
              }}
            />
          )}

          {view === 'admin_dashboard' && (
            <AdminDashboardView
              state={state}
              lang={lang}
              onGoUsers={() => navigate('admin_users')}
              onGoProps={() => navigate('admin_properties')}
            />
          )}

          {view === 'admin_users' && (
            <AdminUsersView
              state={state}
              currentAdmin={currentUser}
              lang={lang}
              onToggleUserStatus={(targetId) => {
                setState(toggleUserStatus(state, currentUser.id, targetId));
                showToast(
                  lang === 'ar' ? 'تم تحديث حالة الحساب.' : 'Account status updated.'
                );
              }}
            />
          )}

          {view === 'admin_properties' && (
            <AdminPropertiesView
              state={state}
              lang={lang}
              onVerify={(propId) => {
                setState(verifyProperty(state, propId));
                showToast(lang === 'ar' ? 'تم توثيق العقار.' : 'Property verified.');
              }}
              onReject={(propId, reason) => {
                setState(rejectProperty(state, propId, reason));
                showToast(lang === 'ar' ? 'تم رفض العقار.' : 'Property rejected.');
              }}
              onTogglePublication={(propId) => {
                setState(togglePropertyPublication(state, propId));
                showToast(
                  lang === 'ar'
                    ? 'تم تحديث حالة النشر.'
                    : 'Publication status updated.'
                );
              }}
            />
          )}
        </main>
      </div>

      {showNotifModal && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="w-full max-w-md rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-4 shadow-lg">
            <div className="flex items-center justify-between">
              <h3 className="font-display text-lg font-bold">{tr(lang, 'notifications')}</h3>
              <button
                type="button"
                onClick={() => setShowNotifModal(false)}
                className="text-xs font-semibold text-[var(--maskan-primary)]"
              >
                {tr(lang, 'close')}
              </button>
            </div>
            <div className="max-h-80 overflow-y-auto divide-y divide-[var(--maskan-border)]">
              {userNotifs.length === 0 ? (
                <p className="py-6 text-center text-xs text-[var(--maskan-text-secondary)]">
                  No notifications.
                </p>
              ) : (
                userNotifs.map((n) => (
                  <div key={n.id} className="py-3 space-y-1">
                    <p className="text-xs font-bold">
                      {lang === 'ar' ? n.titleAr : n.title}
                    </p>
                    <p className="text-xs text-[var(--maskan-text-secondary)]">
                      {lang === 'ar' ? n.bodyAr : n.body}
                    </p>
                    <p className="text-[10px] text-[var(--maskan-text-secondary)] tabular-nums">
                      {n.createdAt}
                    </p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {showResetModal && (
        <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
          <div className="w-full max-w-sm rounded-2xl border border-[var(--maskan-border)] bg-[var(--maskan-surface)] p-6 space-y-4 shadow-lg">
            <h3 className="font-display text-lg font-bold">{tr(lang, 'resetDemo')}</h3>
            <p className="text-xs text-[var(--maskan-text-secondary)]">
              {tr(lang, 'sampleNotice')}
            </p>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setShowResetModal(false)}
                className="rounded-xl border border-[var(--maskan-border)] px-4 py-2 text-xs font-semibold"
              >
                {tr(lang, 'close')}
              </button>
              <button
                type="button"
                onClick={handleResetDemo}
                className="rounded-xl bg-[var(--maskan-primary)] text-white px-4 py-2 text-xs font-semibold"
              >
                {tr(lang, 'resetDemo')}
              </button>
            </div>
          </div>
        </div>
      )}

      {toast && (
        <div className="fixed bottom-5 start-1/2 -translate-x-1/2 rtl:translate-x-1/2 z-50 rounded-xl bg-[#261D18] text-[#F5EBDD] border border-[var(--maskan-primary)]/40 px-4 py-2.5 text-xs font-semibold shadow-lg">
          {toast}
        </div>
      )}
    </div>
  );
}
