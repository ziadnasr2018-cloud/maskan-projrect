import { createInitialSeedData } from '../data/seed';
import { localizeCity, localizeType } from '../i18n';
import {
  AvailabilityStatus,
  FilterState,
  Language,
  MaskanDatabaseState,
  MatchBreakdown,
  Property,
  PropertyType,
  PublicationStatus,
  Role,
  SmartSearchResult,
  TenantPreferences,
  TenantSubtype,
  ThemeMode,
  User,
} from '../types';

const STORAGE_KEY = 'maskan_web_state_v1';
const UI_PREFS_KEY = 'maskan_web_prefs_v1';

export interface UiPrefs {
  lang: Language;
  theme: ThemeMode;
  rememberedEmail: string;
}

export function loadUiPrefs(): UiPrefs {
  try {
    const raw = localStorage.getItem(UI_PREFS_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as Partial<UiPrefs>;
      return {
        lang: parsed.lang === 'ar' ? 'ar' : 'en',
        theme: parsed.theme === 'dark' ? 'dark' : 'light',
        rememberedEmail: typeof parsed.rememberedEmail === 'string' ? parsed.rememberedEmail : '',
      };
    }
  } catch {
    // Fallback to defaults
  }
  return { lang: 'en', theme: 'light', rememberedEmail: '' };
}

export function saveUiPrefs(prefs: UiPrefs): void {
  try {
    localStorage.setItem(UI_PREFS_KEY, JSON.stringify(prefs));
  } catch {
    // Ignore storage quota issues
  }
}

export function loadState(): MaskanDatabaseState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as MaskanDatabaseState;
      if (parsed && Array.isArray(parsed.users) && Array.isArray(parsed.properties)) {
        return parsed;
      }
    }
  } catch {
    // Fallback to fresh seed data
  }
  const initial = createInitialSeedData();
  saveState(initial);
  return initial;
}

export function saveState(state: MaskanDatabaseState): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // Ignore storage quota issues
  }
}

export function resetDemoData(): MaskanDatabaseState {
  const fresh = createInitialSeedData();
  saveState(fresh);
  return fresh;
}

export function nowTimestamp(): string {
  const d = new Date();
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  const hh = String(d.getHours()).padStart(2, '0');
  const min = String(d.getMinutes()).padStart(2, '0');
  return `${yyyy}-${mm}-${dd} ${hh}:${min}`;
}

export function formatEgp(amount: number, lang: Language): string {
  const formatted = Math.round(amount).toLocaleString('en-US');
  return lang === 'ar' ? `${formatted} ج.م` : `${formatted} EGP`;
}

export function defaultFilters(): FilterState {
  return {
    search: '',
    city: 'All',
    neighborhood: 'All',
    minRent: '',
    maxRent: '',
    propertyType: 'All',
    bedrooms: 'Any',
    bathrooms: 'Any',
    furnishing: 'Any',
    verifiedOnly: false,
    availableOnly: false,
    facilities: [],
    distancePreference: 'Any',
    stayDuration: 'Any',
    sortBy: 'best_match',
  };
}

export function authenticateUser(
  state: MaskanDatabaseState,
  email: string,
  password: string,
  lang: Language
): { ok: true; user: User } | { ok: false; error: string } {
  const cleanEmail = email.trim().toLowerCase();
  if (!cleanEmail || !password) {
    return {
      ok: false,
      error: lang === 'ar' ? 'يرجى إدخال البريد الإلكتروني وكلمة المرور.' : 'Please enter both email and password.',
    };
  }
  const found = state.users.find((u) => u.email.toLowerCase() === cleanEmail);
  if (!found || found.password !== password) {
    return {
      ok: false,
      error:
        lang === 'ar'
          ? 'البريد الإلكتروني أو كلمة المرور غير صحيحة.'
          : 'Invalid email or password.',
    };
  }
  if (found.status !== 'active') {
    return {
      ok: false,
      error:
        lang === 'ar'
          ? 'تم إيقاف هذا الحساب. تواصل مع المسؤول.'
          : 'This account has been deactivated by an administrator.',
    };
  }
  return { ok: true, user: found };
}

export interface RegisterPayload {
  fullName: string;
  email: string;
  phone: string;
  password: string;
  confirmPassword: string;
  role: 'tenant' | 'host';
  subtype: TenantSubtype;
  university: string;
  major: string;
  workplace: string;
  nationality: string;
  preferredLanguage: Language;
}

export function registerUser(
  state: MaskanDatabaseState,
  payload: RegisterPayload,
  lang: Language
): { ok: true; state: MaskanDatabaseState; user: User } | { ok: false; error: string } {
  if ((payload.role as Role) === 'admin') {
    return {
      ok: false,
      error:
        lang === 'ar'
          ? 'لا يسمح التسجيل العادي بإنشاء حسابات مسؤول.'
          : 'Standard registration cannot create Administrator accounts.',
    };
  }
  const fullName = payload.fullName.trim();
  const email = payload.email.trim().toLowerCase();
  const phone = payload.phone.trim();
  if (fullName.length < 2) {
    return {
      ok: false,
      error: lang === 'ar' ? 'يرجى إدخال الاسم الكامل.' : 'Please enter your full name.',
    };
  }
  if (!email.includes('@') || !email.includes('.')) {
    return {
      ok: false,
      error: lang === 'ar' ? 'البريد الإلكتروني غير صالح.' : 'Please enter a valid email address.',
    };
  }
  if (state.users.some((u) => u.email.toLowerCase() === email)) {
    return {
      ok: false,
      error: lang === 'ar' ? 'هذا البريد الإلكتروني مسجل بالفعل.' : 'An account with this email already exists.',
    };
  }
  if (phone.replace(/\D/g, '').length < 8) {
    return {
      ok: false,
      error: lang === 'ar' ? 'يرجى إدخال رقم هاتف مصري صحيح.' : 'Please enter a valid phone number.',
    };
  }
  if (payload.password.length < 6) {
    return {
      ok: false,
      error: lang === 'ar' ? 'يجب ألا تقل كلمة المرور عن ٦ أحرف.' : 'Password must be at least 6 characters.',
    };
  }
  if (payload.password !== payload.confirmPassword) {
    return {
      ok: false,
      error: lang === 'ar' ? 'كلمتا المرور غير متطابقتين.' : 'Passwords do not match.',
    };
  }

  const newId = state.nextIds.user;
  const newUser: User = {
    id: newId,
    fullName,
    email,
    phone,
    password: payload.password,
    role: payload.role,
    subtype: payload.role === 'tenant' ? payload.subtype : null,
    status: 'active',
    university: payload.university.trim(),
    major: payload.major.trim(),
    workplace: payload.workplace.trim(),
    nationality: payload.nationality.trim() || 'Egyptian',
    preferredLanguage: payload.preferredLanguage,
    bio:
      payload.role === 'host'
        ? 'Property host on MASKAN.'
        : 'Looking for verified accommodation in Egypt.',
    createdAt: nowTimestamp(),
  };

  const nextPreferences = { ...state.preferences };
  if (newUser.role === 'tenant') {
    nextPreferences[newId] = {
      userId: newId,
      preferredCity: payload.subtype === 'student' ? 'Benha' : 'Cairo',
      preferredNeighborhood: payload.subtype === 'student' ? 'Al-Ahram' : 'Any',
      minBudget: payload.subtype === 'student' ? 1800 : 4000,
      maxBudget: payload.subtype === 'student' ? 4500 : 14000,
      propertyTypes:
        payload.subtype === 'foreign_guest'
          ? ['Host Family', 'Studio', 'Private Apartment']
          : ['Private Room', 'Shared Accommodation', 'Studio'],
      furnishing: 'furnished',
      bedrooms: 1,
      bathrooms: 1,
      stayDuration: payload.subtype === 'student' ? 'Academic Year (9 months)' : '6 months',
      distancePreference: 'Walking distance (< 15 min)',
      facilities: ['High-Speed Wi-Fi', 'Air Conditioning'],
      university: newUser.university,
      universityDistance: 'Walking distance (< 15 min)',
      workplace: newUser.workplace,
      workplaceDistance: 'Short transit (< 25 min)',
      nationality: newUser.nationality,
      preferredLanguage: newUser.preferredLanguage,
      onboardingCompleted: false,
    };
  }

  const nextState: MaskanDatabaseState = {
    ...state,
    users: [...state.users, newUser],
    preferences: nextPreferences,
    notifications: [
      {
        id: state.nextIds.notification,
        userId: newId,
        title: 'Welcome to MASKAN',
        titleAr: 'مرحباً بك في مسكن',
        body: 'Your account is active. Complete your preferences or explore Egyptian listings right away.',
        bodyAr: 'حسابك مفعل الآن. يمكنك إكمال تفضيلاتك أو استكشاف العقارات فوراً.',
        isRead: false,
        createdAt: nowTimestamp(),
      },
      ...state.notifications,
    ],
    nextIds: {
      ...state.nextIds,
      user: newId + 1,
      notification: state.nextIds.notification + 1,
    },
  };
  saveState(nextState);
  return { ok: true, state: nextState, user: newUser };
}

export function computeMatchScore(
  prop: Property,
  prefs: TenantPreferences | undefined,
  lang: Language
): MatchBreakdown {
  if (!prefs) {
    return {
      total: 82,
      budgetScore: 28,
      locationScore: 24,
      typeScore: 12,
      furnishingScore: 10,
      facilitiesScore: 8,
      reasons: [
        lang === 'ar' ? 'عقار جاهز للاستعراض في السوق المصري' : 'Ready Egyptian rental listing',
      ],
    };
  }

  const reasons: string[] = [];

  // 1. Budget (35 pts)
  let budgetScore = 0;
  if (prop.monthlyRent >= prefs.minBudget && prop.monthlyRent <= prefs.maxBudget) {
    budgetScore = 35;
    reasons.push(
      lang === 'ar'
        ? `الإيجار (${formatEgp(prop.monthlyRent, lang)}) ضمن ميزانيتك المحددة`
        : `Rent (${formatEgp(prop.monthlyRent, lang)}) fits within your monthly budget`
    );
  } else if (prop.monthlyRent < prefs.minBudget) {
    budgetScore = 29;
    reasons.push(
      lang === 'ar'
        ? `سعر اقتصادي أقل من الحد الأدنى لميزانيتك (${formatEgp(prop.monthlyRent, lang)})`
        : `Budget-friendly option below your target range (${formatEgp(prop.monthlyRent, lang)})`
    );
  } else {
    const overRatio = (prop.monthlyRent - prefs.maxBudget) / Math.max(1, prefs.maxBudget);
    if (overRatio <= 0.2) {
      budgetScore = 20;
      reasons.push(
        lang === 'ar'
          ? 'أعلى قليلاً من أقصى ميزانية لديك (ضمن ٢٠٪)'
          : 'Slightly above your max budget (within 20%)'
      );
    } else {
      budgetScore = Math.max(4, Math.round(14 * Math.max(0, 1 - overRatio)));
    }
  }

  // 2. Location (30 pts)
  let locationScore = 6;
  if (prefs.preferredCity && prefs.preferredCity !== 'Any' && prop.city === prefs.preferredCity) {
    locationScore = 22;
    if (
      prefs.preferredNeighborhood &&
      prefs.preferredNeighborhood !== 'Any' &&
      prop.neighborhood === prefs.preferredNeighborhood
    ) {
      locationScore = 30;
      reasons.push(
        lang === 'ar'
          ? `يطابق موقعك المفضل (${localizeCity(prop.city, lang)} - ${prop.neighborhood})`
          : `Matches your preferred neighborhood (${prop.neighborhood}, ${prop.city})`
      );
    } else {
      reasons.push(
        lang === 'ar'
          ? `في مدينتك المفضلة (${localizeCity(prop.city, lang)})`
          : `Located in your preferred city (${prop.city})`
      );
    }
  }

  // 3. Property type (15 pts)
  let typeScore = 5;
  if (!prefs.propertyTypes.length || prefs.propertyTypes.includes(prop.propertyType)) {
    typeScore = 15;
    reasons.push(
      lang === 'ar'
        ? `يناسب نوع السكن المطلوب (${localizeType(prop.propertyType, lang)})`
        : `Matches preferred housing type (${prop.propertyType})`
    );
  }

  // 4. Furnishing (10 pts)
  let furnishingScore = 3;
  if (prefs.furnishing === 'any' || prop.furnishing === prefs.furnishing) {
    furnishingScore = 10;
  }

  // 5. Facilities & rooms (10 pts)
  const wantedFacilities = prefs.facilities || [];
  let facilitiesScore = 5;
  if (wantedFacilities.length > 0) {
    const overlap = wantedFacilities.filter((f) => prop.facilities.includes(f));
    const ratio = overlap.length / wantedFacilities.length;
    facilitiesScore = Math.round(ratio * 7) + (prop.bedrooms >= prefs.bedrooms ? 3 : 1);
    if (overlap.length > 0) {
      reasons.push(
        lang === 'ar'
          ? `يوفر ${overlap.length} من المرافق التي طلبتها`
          : `Includes ${overlap.length} of your preferred facilities`
      );
    }
  }

  const total = Math.min(100, budgetScore + locationScore + typeScore + furnishingScore + facilitiesScore);
  return {
    total,
    budgetScore,
    locationScore,
    typeScore,
    furnishingScore,
    facilitiesScore,
    reasons: reasons.slice(0, 4),
  };
}

export function discoverProperties(
  state: MaskanDatabaseState,
  filters: FilterState,
  prefs: TenantPreferences | undefined,
  lang: Language
): Array<{ property: Property; match: MatchBreakdown }> {
  const kw = filters.search.trim().toLowerCase();
  const minR = filters.minRent ? Number(filters.minRent) : null;
  const maxR = filters.maxRent ? Number(filters.maxRent) : null;
  const minBeds = filters.bedrooms !== 'Any' ? Number(filters.bedrooms) : null;
  const minBaths = filters.bathrooms !== 'Any' ? Number(filters.bathrooms) : null;

  const filtered = state.properties.filter((prop) => {
    if (prop.publicationStatus !== 'published') return false;
    if (filters.verifiedOnly && prop.verificationStatus !== 'verified') return false;
    if (filters.availableOnly && prop.availabilityStatus !== 'available') return false;
    if (filters.city !== 'All' && prop.city !== filters.city) return false;
    if (filters.neighborhood !== 'All' && prop.neighborhood !== filters.neighborhood) return false;
    if (filters.propertyType !== 'All' && prop.propertyType !== filters.propertyType) return false;
    if (filters.furnishing !== 'Any' && prop.furnishing !== filters.furnishing.toLowerCase()) return false;
    if (minR !== null && !Number.isNaN(minR) && prop.monthlyRent < minR) return false;
    if (maxR !== null && !Number.isNaN(maxR) && prop.monthlyRent > maxR) return false;
    if (minBeds !== null && !Number.isNaN(minBeds) && prop.bedrooms < minBeds) return false;
    if (minBaths !== null && !Number.isNaN(minBaths) && prop.bathrooms < minBaths) return false;
    if (filters.facilities.length > 0 && !filters.facilities.every((f) => prop.facilities.includes(f))) {
      return false;
    }
    if (kw) {
      const haystack = [
        prop.title,
        prop.titleAr,
        prop.description,
        prop.descriptionAr,
        prop.city,
        localizeCity(prop.city, 'ar'),
        prop.neighborhood,
        prop.address,
        prop.propertyType,
        localizeType(prop.propertyType, 'ar'),
        prop.distanceNote,
      ]
        .join(' ')
        .toLowerCase();
      if (!haystack.includes(kw)) return false;
    }
    return true;
  });

  const enriched = filtered.map((property) => ({
    property,
    match: computeMatchScore(property, prefs, lang),
  }));

  enriched.sort((a, b) => {
    if (filters.sortBy === 'lowest_price') return a.property.monthlyRent - b.property.monthlyRent;
    if (filters.sortBy === 'highest_price') return b.property.monthlyRent - a.property.monthlyRent;
    if (filters.sortBy === 'recently_added') return b.property.id - a.property.id;
    return b.match.total - a.match.total || a.property.monthlyRent - b.property.monthlyRent;
  });

  return enriched;
}

function normalizeArabicDigits(input: string): string {
  const arabicDigits = '٠١٢٣٤٥٦٧٨٩';
  return input.replace(/[٠-٩]/g, (d) => String(arabicDigits.indexOf(d)));
}

export function smartSearch(
  state: MaskanDatabaseState,
  rawQuery: string,
  prefs: TenantPreferences | undefined,
  lang: Language
): SmartSearchResult {
  const normalized = normalizeArabicDigits(rawQuery).toLowerCase().trim();
  const candidates = state.properties.filter(
    (p) => p.publicationStatus === 'published' && p.availabilityStatus === 'available'
  );

  if (!normalized) {
    const top = candidates
      .map((p) => ({ p, m: computeMatchScore(p, prefs, lang) }))
      .sort((a, b) => b.m.total - a.m.total)
      .slice(0, 3);
    return {
      reply:
        lang === 'ar'
          ? 'إليك أفضل العقارات المتاحة حالياً بناءً على تفضيلاتك.'
          : 'Here are top available Egyptian homes matching your profile.',
      matchedIds: top.map((x) => x.p.id),
      reasons: Object.fromEntries(top.map((x) => [String(x.p.id), x.m.reasons[0] || ''])),
    };
  }

  // Extract budget number
  const numMatch = normalized.match(/\b(\d{3,6})\b/);
  const maxBudget = numMatch ? Number(numMatch[1]) : null;

  // Detect cities/areas
  const cityHints: string[] = [];
  if (/benha|بنها/.test(normalized)) cityHints.push('Benha');
  if (/cairo|القاهرة|zamalek|الزمالك|maadi|المعادي|heliopolis|مصر الجديدة|korba|الكوربة|nasr|مدينة نصر/.test(normalized)) {
    cityHints.push('Cairo');
  }
  if (/giza|الجيزة|dokki|الدقي|mohandessin|المهندسين/.test(normalized)) cityHints.push('Giza');
  if (/alex|اسكندرية|إسكندرية|الإسكندرية|stanley|ستانلي|smouha|سموحة/.test(normalized)) {
    cityHints.push('Alexandria');
  }

  // Detect type & furnishing & facilities
  const wantsFurnished = /\bfurnished\b|مفروش/.test(normalized) && !/unfurnished|غير مفروش/.test(normalized);
  const wantsUnfurnished = /unfurnished|غير مفروش/.test(normalized);
  const typeHints: PropertyType[] = [];
  if (/\broom\b|غرفة/.test(normalized)) typeHints.push('Private Room');
  if (/studio|ستوديو/.test(normalized)) typeHints.push('Studio');
  if (/shared|مشترك/.test(normalized)) typeHints.push('Shared Accommodation');
  if (/bed|سرير/.test(normalized)) typeHints.push('Individual Bed');
  if (/apartment|flat|شقة/.test(normalized)) typeHints.push('Private Apartment');
  if (/family|عائل/.test(normalized)) typeHints.push('Host Family');

  const facilityHints: string[] = [];
  if (/wifi|wi-fi|واي فاي|انترنت|نت/.test(normalized)) facilityHints.push('High-Speed Wi-Fi');
  if (/\bac\b|air cond|تكييف/.test(normalized)) facilityHints.push('Air Conditioning');
  if (/desk|study|مذاكر|مكتب/.test(normalized)) facilityHints.push('Study Desk');
  if (/sea|بحر/.test(normalized)) facilityHints.push('Sea View');
  if (/meal|وجبات|أكل/.test(normalized)) facilityHints.push('Meals Available');

  const scored = candidates.map((p) => {
    let score = computeMatchScore(p, prefs, lang).total * 0.25;
    const notes: string[] = [];

    if (cityHints.length > 0) {
      if (cityHints.includes(p.city)) {
        score += 40;
        notes.push(lang === 'ar' ? `في ${localizeCity(p.city, lang)}` : `In ${p.city}`);
      } else {
        score -= 25;
      }
    }
    if (maxBudget !== null) {
      if (p.monthlyRent <= maxBudget) {
        score += 35;
        notes.push(
          lang === 'ar'
            ? `ضمن ميزانية ${formatEgp(maxBudget, lang)}`
            : `Within ${formatEgp(maxBudget, lang)} budget`
        );
      } else if (p.monthlyRent <= maxBudget * 1.15) {
        score += 10;
      } else {
        score -= 30;
      }
    }
    if (typeHints.length > 0 && typeHints.includes(p.propertyType)) {
      score += 22;
      notes.push(localizeType(p.propertyType, lang));
    }
    if (wantsFurnished && p.furnishing === 'furnished') score += 12;
    if (wantsUnfurnished && p.furnishing === 'unfurnished') score += 15;
    const facMatches = facilityHints.filter((f) => p.facilities.includes(f));
    score += facMatches.length * 8;

    return { p, score, reason: notes.join(' · ') };
  });

  const ranked = scored
    .filter((item) => item.score > 10)
    .sort((a, b) => b.score - a.score)
    .slice(0, 4);

  if (ranked.length === 0) {
    const fallback = candidates.slice(0, 3);
    return {
      reply:
        lang === 'ar'
          ? 'لم أجد تطابقاً حرفياً مع جميع الشروط، لكن هذه أقرب الخيارات المتاحة في مسكن:'
          : 'No exact match met every constraint, so here are the closest available listings:',
      matchedIds: fallback.map((p) => p.id),
      reasons: Object.fromEntries(
        fallback.map((p) => [String(p.id), `${localizeCity(p.city, lang)} · ${formatEgp(p.monthlyRent, lang)}`])
      ),
    };
  }

  return {
    reply:
      lang === 'ar'
        ? `تم العثور على ${ranked.length} خيارات متاحة تناسب طلبك:`
        : `Found ${ranked.length} available Egyptian homes matching your request:`,
    matchedIds: ranked.map((r) => r.p.id),
    reasons: Object.fromEntries(
      ranked.map((r) => [
        String(r.p.id),
        r.reason || `${localizeCity(r.p.city, lang)} · ${formatEgp(r.p.monthlyRent, lang)}`,
      ])
    ),
  };
}

export function toggleFavorite(
  state: MaskanDatabaseState,
  userId: number,
  propertyId: number
): MaskanDatabaseState {
  const exists = state.favorites.some((f) => f.userId === userId && f.propertyId === propertyId);
  const favorites = exists
    ? state.favorites.filter((f) => !(f.userId === userId && f.propertyId === propertyId))
    : [...state.favorites, { userId, propertyId, createdAt: nowTimestamp() }];
  const next = { ...state, favorites };
  saveState(next);
  return next;
}

export function submitRentalRequest(
  state: MaskanDatabaseState,
  tenantId: number,
  propertyId: number,
  moveInDate: string,
  stayDuration: string,
  message: string,
  lang: Language
): { ok: true; state: MaskanDatabaseState } | { ok: false; error: string } {
  const prop = state.properties.find((p) => p.id === propertyId);
  if (!prop || prop.publicationStatus !== 'published') {
    return {
      ok: false,
      error: lang === 'ar' ? 'هذا العقار غير متاح حالياً.' : 'This property is not available.',
    };
  }
  if (prop.availabilityStatus !== 'available') {
    return {
      ok: false,
      error:
        lang === 'ar'
          ? 'لا يمكن إرسال طلب إيجار لعقار مشغول أو غير متاح.'
          : 'Cannot submit a rental request for an occupied or unavailable property.',
    };
  }
  const duplicate = state.rentalRequests.some(
    (r) =>
      r.tenantId === tenantId &&
      r.propertyId === propertyId &&
      (r.status === 'pending' || r.status === 'accepted')
  );
  if (duplicate) {
    return {
      ok: false,
      error:
        lang === 'ar'
          ? 'لديك بالفعل طلب إيجار نشط أو مقبول لهذا العقار.'
          : 'You already have an active pending or accepted request for this property.',
    };
  }
  if (!moveInDate.trim()) {
    return {
      ok: false,
      error: lang === 'ar' ? 'يرجى تحديد تاريخ الانتقال المطلوب.' : 'Please choose a move-in date.',
    };
  }

  const tenant = state.users.find((u) => u.id === tenantId);
  const reqId = state.nextIds.request;
  const notifId = state.nextIds.notification;

  const next: MaskanDatabaseState = {
    ...state,
    rentalRequests: [
      {
        id: reqId,
        propertyId,
        tenantId,
        hostId: prop.hostId,
        moveInDate: moveInDate.trim(),
        stayDuration,
        message: message.trim() || 'Interested in renting this accommodation.',
        status: 'pending',
        createdAt: nowTimestamp(),
      },
      ...state.rentalRequests,
    ],
    notifications: [
      {
        id: notifId,
        userId: prop.hostId,
        title: 'New Rental Request',
        titleAr: 'طلب إيجار جديد',
        body: `${tenant?.fullName ?? 'A tenant'} requested "${prop.title}".`,
        bodyAr: `أرسل ${tenant?.fullName ?? 'مستأجر'} طلب إيجار لعقار "${prop.titleAr}".`,
        isRead: false,
        createdAt: nowTimestamp(),
      },
      ...state.notifications,
    ],
    nextIds: {
      ...state.nextIds,
      request: reqId + 1,
      notification: notifId + 1,
    },
  };
  saveState(next);
  return { ok: true, state: next };
}

export function respondToRentalRequest(
  state: MaskanDatabaseState,
  actor: User,
  requestId: number,
  decision: 'accepted' | 'rejected'
): MaskanDatabaseState {
  const req = state.rentalRequests.find((r) => r.id === requestId);
  if (!req || (actor.role !== 'admin' && req.hostId !== actor.id)) return state;
  const prop = state.properties.find((p) => p.id === req.propertyId);
  const notifId = state.nextIds.notification;
  const next: MaskanDatabaseState = {
    ...state,
    rentalRequests: state.rentalRequests.map((r) =>
      r.id === requestId ? { ...r, status: decision } : r
    ),
    notifications: [
      {
        id: notifId,
        userId: req.tenantId,
        title: decision === 'accepted' ? 'Rental Request Accepted' : 'Rental Request Declined',
        titleAr: decision === 'accepted' ? 'تم قبول طلب الإيجار' : 'تم رفض طلب الإيجار',
        body:
          decision === 'accepted'
            ? `Your request for "${prop?.title ?? 'listing'}" was accepted by the host.`
            : `Your request for "${prop?.title ?? 'listing'}" was declined.`,
        bodyAr:
          decision === 'accepted'
            ? `تم قبول طلبك لعقار "${prop?.titleAr ?? ''}" من قبل المضيف.`
            : `تم رفض طلبك لعقار "${prop?.titleAr ?? ''}".`,
        isRead: false,
        createdAt: nowTimestamp(),
      },
      ...state.notifications,
    ],
    nextIds: { ...state.nextIds, notification: notifId + 1 },
  };
  saveState(next);
  return next;
}

export function cancelRentalRequest(
  state: MaskanDatabaseState,
  tenantId: number,
  requestId: number
): MaskanDatabaseState {
  const next: MaskanDatabaseState = {
    ...state,
    rentalRequests: state.rentalRequests.map((r) =>
      r.id === requestId && r.tenantId === tenantId && r.status === 'pending'
        ? { ...r, status: 'cancelled' }
        : r
    ),
  };
  saveState(next);
  return next;
}

export function sendHostMessage(
  state: MaskanDatabaseState,
  senderId: number,
  propertyId: number,
  message: string
): MaskanDatabaseState {
  const prop = state.properties.find((p) => p.id === propertyId);
  if (!prop || !message.trim()) return state;
  const sender = state.users.find((u) => u.id === senderId);
  const msgId = state.nextIds.message;
  const notifId = state.nextIds.notification;
  const next: MaskanDatabaseState = {
    ...state,
    hostMessages: [
      {
        id: msgId,
        propertyId,
        senderId,
        recipientId: prop.hostId,
        message: message.trim(),
        createdAt: nowTimestamp(),
      },
      ...state.hostMessages,
    ],
    notifications: [
      {
        id: notifId,
        userId: prop.hostId,
        title: 'New Message About Listing',
        titleAr: 'رسالة جديدة حول عقارك',
        body: `${sender?.fullName ?? 'Tenant'}: "${message.trim().slice(0, 70)}"`,
        bodyAr: `${sender?.fullName ?? 'مستأجر'}: "${message.trim().slice(0, 70)}"`,
        isRead: false,
        createdAt: nowTimestamp(),
      },
      ...state.notifications,
    ],
    nextIds: {
      ...state.nextIds,
      message: msgId + 1,
      notification: notifId + 1,
    },
  };
  saveState(next);
  return next;
}

export interface HostPropertyDraft {
  id?: number;
  title: string;
  titleAr: string;
  description: string;
  descriptionAr: string;
  propertyType: PropertyType;
  city: string;
  neighborhood: string;
  address: string;
  monthlyRent: number;
  deposit: number;
  utilities: string;
  contractType: string;
  bedrooms: number;
  bathrooms: number;
  beds: number;
  furnishing: 'furnished' | 'unfurnished';
  availableDate: string;
  stayDurationMin: string;
  distanceNote: string;
  facilities: string[];
  houseRules: string[];
  sharedAvailableBeds: number;
  sharedRoomType: string;
  sharedFacilitiesText: string;
  hostFamilyRoomDetails: string;
  hostFamilyMeals: boolean;
  hostFamilyRules: string;
  images: Array<{ imagePath: string; isPrimary: boolean; caption: string }>;
  publish: boolean;
}

export function saveHostProperty(
  state: MaskanDatabaseState,
  hostId: number,
  draft: HostPropertyDraft,
  lang: Language
): { ok: true; state: MaskanDatabaseState; property: Property } | { ok: false; error: string } {
  if (!draft.title.trim() || !draft.address.trim() || draft.monthlyRent <= 0) {
    return {
      ok: false,
      error:
        lang === 'ar'
          ? 'يرجى إدخال عنوان العقار والموقع التفصيلي والإيجار الشهري الصحيح.'
          : 'Please enter property title, address, and a valid monthly EGP rent.',
    };
  }

  let nextImgId = state.nextIds.image;
  const isShared = draft.propertyType === 'Shared Accommodation' || draft.propertyType === 'Individual Bed';
  const isHostFamily = draft.propertyType === 'Host Family';

  if (draft.id) {
    const existing = state.properties.find((p) => p.id === draft.id && p.hostId === hostId);
    if (!existing) {
      return { ok: false, error: 'Property not found.' };
    }
    const mappedImages = draft.images.map((im) => ({
      id: nextImgId++,
      propertyId: existing.id,
      imagePath: im.imagePath,
      isPrimary: im.isPrimary,
      caption: im.caption || draft.title,
    }));
    const updated: Property = {
      ...existing,
      title: draft.title.trim(),
      titleAr: draft.titleAr.trim() || draft.title.trim(),
      description: draft.description.trim(),
      descriptionAr: draft.descriptionAr.trim() || draft.description.trim(),
      propertyType: draft.propertyType,
      city: draft.city,
      neighborhood: draft.neighborhood,
      address: draft.address.trim(),
      monthlyRent: Math.round(draft.monthlyRent),
      deposit: Math.round(draft.deposit),
      utilities: draft.utilities.trim(),
      contractType: draft.contractType.trim(),
      bedrooms: draft.bedrooms,
      bathrooms: draft.bathrooms,
      beds: draft.beds,
      furnishing: draft.furnishing,
      availableDate: draft.availableDate,
      stayDurationMin: draft.stayDurationMin,
      distanceNote: draft.distanceNote.trim(),
      facilities: draft.facilities,
      houseRules: draft.houseRules,
      sharedDetails: isShared
        ? {
            availableBeds: draft.sharedAvailableBeds,
            roomType: draft.sharedRoomType,
            sharedFacilities: draft.sharedFacilitiesText
              .split(',')
              .map((s) => s.trim())
              .filter(Boolean),
          }
        : null,
      hostFamilyDetails: isHostFamily
        ? {
            privateRoomDetails: draft.hostFamilyRoomDetails.trim(),
            mealsIncluded: draft.hostFamilyMeals,
            wifiIncluded: true,
            familyRules: draft.hostFamilyRules.trim(),
          }
        : null,
      publicationStatus: draft.publish ? 'published' : 'draft',
      images: mappedImages,
    };

    const next: MaskanDatabaseState = {
      ...state,
      properties: state.properties.map((p) => (p.id === existing.id ? updated : p)),
      nextIds: { ...state.nextIds, image: nextImgId },
    };
    saveState(next);
    return { ok: true, state: next, property: updated };
  }

  const newPropId = state.nextIds.property;
  const mappedImages = draft.images.map((im) => ({
    id: nextImgId++,
    propertyId: newPropId,
    imagePath: im.imagePath,
    isPrimary: im.isPrimary,
    caption: im.caption || draft.title,
  }));

  const created: Property = {
    id: newPropId,
    hostId,
    title: draft.title.trim(),
    titleAr: draft.titleAr.trim() || draft.title.trim(),
    description: draft.description.trim(),
    descriptionAr: draft.descriptionAr.trim() || draft.description.trim(),
    propertyType: draft.propertyType,
    city: draft.city,
    neighborhood: draft.neighborhood,
    address: draft.address.trim(),
    monthlyRent: Math.round(draft.monthlyRent),
    deposit: Math.round(draft.deposit),
    utilities: draft.utilities.trim(),
    contractType: draft.contractType.trim(),
    bedrooms: draft.bedrooms,
    bathrooms: draft.bathrooms,
    beds: draft.beds,
    furnishing: draft.furnishing,
    availableDate: draft.availableDate,
    stayDurationMin: draft.stayDurationMin,
    distanceNote: draft.distanceNote.trim(),
    facilities: draft.facilities,
    houseRules: draft.houseRules,
    sharedDetails: isShared
      ? {
          availableBeds: draft.sharedAvailableBeds,
          roomType: draft.sharedRoomType,
          sharedFacilities: draft.sharedFacilitiesText
            .split(',')
            .map((s) => s.trim())
            .filter(Boolean),
        }
      : null,
    hostFamilyDetails: isHostFamily
      ? {
          privateRoomDetails: draft.hostFamilyRoomDetails.trim(),
          mealsIncluded: draft.hostFamilyMeals,
          wifiIncluded: true,
          familyRules: draft.hostFamilyRules.trim(),
        }
      : null,
    architecturalCode: `ARCH-${draft.city.slice(0, 3).toUpperCase()}-${String(newPropId).padStart(2, '0')}`,
    verificationStatus: 'pending',
    rejectionReason: '',
    publicationStatus: draft.publish ? 'published' : 'draft',
    availabilityStatus: 'available',
    createdAt: nowTimestamp(),
    images: mappedImages,
  };

  const next: MaskanDatabaseState = {
    ...state,
    properties: [created, ...state.properties],
    nextIds: {
      ...state.nextIds,
      property: newPropId + 1,
      image: nextImgId,
    },
  };
  saveState(next);
  return { ok: true, state: next, property: created };
}

export function deleteHostProperty(
  state: MaskanDatabaseState,
  hostId: number,
  propertyId: number
): MaskanDatabaseState {
  const prop = state.properties.find((p) => p.id === propertyId && p.hostId === hostId);
  if (!prop) return state;
  const next: MaskanDatabaseState = {
    ...state,
    properties: state.properties.filter((p) => p.id !== propertyId),
    favorites: state.favorites.filter((f) => f.propertyId !== propertyId),
    rentalRequests: state.rentalRequests.filter((r) => r.propertyId !== propertyId),
  };
  saveState(next);
  return next;
}

export function togglePropertyAvailability(
  state: MaskanDatabaseState,
  hostId: number,
  propertyId: number
): MaskanDatabaseState {
  const order: AvailabilityStatus[] = ['available', 'occupied', 'unavailable'];
  const next: MaskanDatabaseState = {
    ...state,
    properties: state.properties.map((p) => {
      if (p.id !== propertyId || p.hostId !== hostId) return p;
      const idx = order.indexOf(p.availabilityStatus);
      return { ...p, availabilityStatus: order[(idx + 1) % order.length] };
    }),
  };
  saveState(next);
  return next;
}

export function verifyProperty(state: MaskanDatabaseState, propertyId: number): MaskanDatabaseState {
  const prop = state.properties.find((p) => p.id === propertyId);
  if (!prop) return state;
  const notifId = state.nextIds.notification;
  const next: MaskanDatabaseState = {
    ...state,
    properties: state.properties.map((p) =>
      p.id === propertyId
        ? {
            ...p,
            verificationStatus: 'verified',
            rejectionReason: '',
            publicationStatus: p.publicationStatus === 'unpublished' ? 'published' : p.publicationStatus,
          }
        : p
    ),
    notifications: [
      {
        id: notifId,
        userId: prop.hostId,
        title: 'Property Verified',
        titleAr: 'تم توثيق العقار',
        body: `"${prop.title}" has been verified by MASKAN moderation.`,
        bodyAr: `تم توثيق عقار "${prop.titleAr}" بنجاح.`,
        isRead: false,
        createdAt: nowTimestamp(),
      },
      ...state.notifications,
    ],
    nextIds: { ...state.nextIds, notification: notifId + 1 },
  };
  saveState(next);
  return next;
}

export function rejectProperty(
  state: MaskanDatabaseState,
  propertyId: number,
  reason: string
): MaskanDatabaseState {
  const cleanReason = reason.trim();
  const prop = state.properties.find((p) => p.id === propertyId);
  if (!prop || !cleanReason) return state;
  const notifId = state.nextIds.notification;
  const next: MaskanDatabaseState = {
    ...state,
    properties: state.properties.map((p) =>
      p.id === propertyId
        ? {
            ...p,
            verificationStatus: 'rejected',
            rejectionReason: cleanReason,
            publicationStatus: 'unpublished',
          }
        : p
    ),
    notifications: [
      {
        id: notifId,
        userId: prop.hostId,
        title: 'Listing Rejected',
        titleAr: 'تم رفض العقار',
        body: `"${prop.title}" was rejected: ${cleanReason}`,
        bodyAr: `تم رفض عقار "${prop.titleAr}": ${cleanReason}`,
        isRead: false,
        createdAt: nowTimestamp(),
      },
      ...state.notifications,
    ],
    nextIds: { ...state.nextIds, notification: notifId + 1 },
  };
  saveState(next);
  return next;
}

export function togglePropertyPublication(
  state: MaskanDatabaseState,
  propertyId: number
): MaskanDatabaseState {
  const next: MaskanDatabaseState = {
    ...state,
    properties: state.properties.map((p) => {
      if (p.id !== propertyId) return p;
      const nextPub: PublicationStatus =
        p.publicationStatus === 'published' ? 'unpublished' : 'published';
      return { ...p, publicationStatus: nextPub };
    }),
  };
  saveState(next);
  return next;
}

export function toggleUserStatus(
  state: MaskanDatabaseState,
  adminId: number,
  targetUserId: number
): MaskanDatabaseState {
  if (adminId === targetUserId) return state;
  const next: MaskanDatabaseState = {
    ...state,
    users: state.users.map((u) =>
      u.id === targetUserId
        ? { ...u, status: u.status === 'active' ? 'inactive' : 'active' }
        : u
    ),
  };
  saveState(next);
  return next;
}

export function markNotificationsRead(
  state: MaskanDatabaseState,
  userId: number
): MaskanDatabaseState {
  const next: MaskanDatabaseState = {
    ...state,
    notifications: state.notifications.map((n) =>
      n.userId === userId ? { ...n, isRead: true } : n
    ),
  };
  saveState(next);
  return next;
}

export function generateDescriptionDraft(
  city: string,
  neighborhood: string,
  propertyType: PropertyType,
  furnishing: 'furnished' | 'unfurnished',
  bedrooms: number,
  facilities: string[]
): { en: string; ar: string } {
  const facStr = facilities.slice(0, 4).join(', ') || 'essential utilities';
  const en = `Fictional sample listing: Well-kept ${furnishing} ${propertyType.toLowerCase()} in ${neighborhood}, ${city} featuring ${bedrooms} bedroom(s) and ${facStr}. Transparent EGP rental terms for students, young professionals, and guests.`;
  const ar = `نموذج إعلان تجريبي: ${localizeType(propertyType, 'ar')} ${
    furnishing === 'furnished' ? 'مفروشة' : 'غير مفروشة'
  } بحالة ممتازة في ${neighborhood}، ${localizeCity(city, 'ar')} وتضم ${bedrooms} غرفة ومرافق أساسية كاملة بشروط إيجار واضحة بالجنيه المصري.`;
  return { en, ar };
}

export function getEgyptianPricingGuidance(
  city: string,
  propertyType: PropertyType,
  lang: Language
): string {
  const ranges: Record<string, Record<PropertyType, string>> = {
    Benha: {
      'Individual Bed': '1,500 – 2,300 EGP',
      'Shared Accommodation': '2,000 – 3,200 EGP',
      'Private Room': '2,600 – 4,000 EGP',
      Studio: '3,800 – 5,500 EGP',
      'Private Apartment': '4,800 – 8,000 EGP',
      'Host Family': '4,200 – 6,000 EGP',
    },
    Cairo: {
      'Individual Bed': '2,200 – 3,500 EGP',
      'Shared Accommodation': '3,000 – 4,800 EGP',
      'Private Room': '4,200 – 6,800 EGP',
      Studio: '8,500 – 14,500 EGP',
      'Private Apartment': '12,000 – 22,000 EGP',
      'Host Family': '5,800 – 8,500 EGP',
    },
    Giza: {
      'Individual Bed': '1,900 – 3,000 EGP',
      'Shared Accommodation': '2,600 – 4,200 EGP',
      'Private Room': '3,800 – 5,800 EGP',
      Studio: '6,800 – 11,500 EGP',
      'Private Apartment': '9,000 – 16,500 EGP',
      'Host Family': '5,200 – 7,500 EGP',
    },
    Alexandria: {
      'Individual Bed': '1,800 – 2,800 EGP',
      'Shared Accommodation': '2,500 – 3,800 EGP',
      'Private Room': '3,400 – 5,200 EGP',
      Studio: '4,800 – 8,200 EGP',
      'Private Apartment': '7,000 – 14,000 EGP',
      'Host Family': '4,800 – 7,000 EGP',
    },
  };
  const range = ranges[city]?.[propertyType] ?? '3,000 – 12,000 EGP';
  return lang === 'ar'
    ? `النطاق الإرشادي في ${localizeCity(city, lang)} لنوع (${localizeType(propertyType, lang)}): ${range} شهرياً.`
    : `Typical Egyptian market range in ${city} for ${propertyType}: ${range} / month.`;
}
