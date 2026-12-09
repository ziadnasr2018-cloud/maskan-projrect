"""
logic.py — Object-Oriented Business Logic, Validation, Deterministic Match Engine,
Bilingual Translations (EN/AR), and Optional Gemini AI Assistant for MASKAN.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from database import DatabaseManager


# ----------------------------------------------------------------------
# Constants & Domain Taxonomies
# ----------------------------------------------------------------------
PROPERTY_TYPES = [
    "Private Apartment",
    "Shared Accommodation",
    "Private Room",
    "Studio",
    "Individual Bed",
    "Host Family",
]

CITIES = ["Benha", "Cairo", "Giza", "Alexandria"]

NEIGHBORHOODS_BY_CITY: Dict[str, List[str]] = {
    "Benha": ["Al-Ahram", "Benha El-Gedida", "Kafr El-Gazzar", "Filla"],
    "Cairo": ["Zamalek", "Maadi", "Heliopolis", "Nasr City", "Downtown", "New Cairo"],
    "Giza": ["Dokki", "Mohandessin", "Agouza", "Haram", "6th of October"],
    "Alexandria": ["Stanley", "Smouha", "Sidi Gaber", "Gleem", "Miami"],
}

FACILITIES_LIST = [
    "High-Speed Wi-Fi",
    "Air Conditioning",
    "Study Desk",
    "Washing Machine",
    "Kitchenette",
    "Balcony",
    "Elevator",
    "Security",
    "Private Bathroom",
    "Meals Available",
    "Sea View",
    "Laundry",
]

STAY_DURATIONS = [
    "1 month",
    "3 months",
    "6 months",
    "Academic Year (9 months)",
    "12 months",
]

DISTANCE_PREFERENCES = [
    "Any",
    "Walking distance (< 15 min)",
    "Short transit (< 25 min)",
    "Commuter (< 45 min)",
]


# ----------------------------------------------------------------------
# Bilingual Dictionary (EN / AR)
# ----------------------------------------------------------------------
TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        "brand_name": "MASKAN",
        "brand_sub": "Feel At Home",
        "slogan": "A home easy to find, safe to stay.",
        "closing": "Ready to feel at home?",
        "demo_notice": "Prototype demo accounts — password for all demo users: Maskan2026!",
        "email": "Email Address",
        "password": "Password",
        "confirm_password": "Confirm Password",
        "full_name": "Full Name",
        "phone": "Phone Number",
        "remember_me": "Remember me",
        "login_btn": "Sign In to MASKAN",
        "create_account": "Create New Account",
        "back_to_login": "Back to Sign In",
        "demo_access": "Quick Demo Access",
        "demo_tenant": "Demo Tenant (Student)",
        "demo_host": "Demo Host",
        "demo_admin": "Demo Admin",
        "language": "Language",
        "theme": "Theme",
        "light": "Warm Cream",
        "dark": "Warm Espresso",
        "logout": "Sign Out",
        "reset_demo": "Reset Demo Data",
        "notifications": "Notifications",
        "search_placeholder": "Search city, neighborhood, or title...",
        "search_btn": "Search",
        "clear_filters": "Clear Filters",
        "egp_month": "EGP / month",
        "egp": "EGP",
        "bedrooms": "Bedrooms",
        "bathrooms": "Bathrooms",
        "beds": "Beds",
        "furnished": "Furnished",
        "unfurnished": "Unfurnished",
        "any": "Any",
        "verified": "Verified",
        "pending": "Pending Verification",
        "rejected": "Rejected",
        "published": "Published",
        "unpublished": "Unpublished",
        "draft": "Draft",
        "available": "Available",
        "occupied": "Occupied",
        "unavailable": "Unavailable",
        "match_score": "Match",
        "view_details": "View Details",
        "favorite": "Save",
        "favorited": "Saved",
        "compare": "Compare",
        "compared": "In Compare",
        # Navigation
        "nav_home": "Home Dashboard",
        "nav_find": "Find a Home",
        "nav_compare": "Compare Properties",
        "nav_favorites": "Saved Favorites",
        "nav_requests": "Rental Requests",
        "nav_preferences": "Preferences",
        "nav_profile": "Profile & Settings",
        "nav_host_dash": "Host Dashboard",
        "nav_host_add": "Add Property",
        "nav_host_manage": "Manage Properties",
        "nav_host_requests": "Incoming Requests",
        "nav_admin_dash": "Admin Dashboard",
        "nav_admin_users": "Manage Users",
        "nav_admin_props": "Property Verification",
        # Roles & Subtypes
        "tenant": "Tenant",
        "host": "Host",
        "admin": "Administrator",
        "student": "Student",
        "worker": "Worker / Professional",
        "foreign_guest": "Foreign Guest",
        # AI Assistant
        "ai_title": "Smart Accommodation Assistant",
        "ai_subtitle": "Describe what you need in natural English or Arabic (e.g., 'Furnished room near Benha University under 4000 EGP').",
        "ai_ask": "Ask Assistant",
        "ai_generate_desc": "AI Generate Description",
        "ai_suggestions": "AI Improvement Tips",
        "ai_explain_match": "AI Explain Match Score",
    },
    "ar": {
        "brand_name": "مسكن — MASKAN",
        "brand_sub": "اشعر وكأنك في بيتك",
        "slogan": "سكن سهل العثور عليه، وآمن للإقامة فيه.",
        "closing": "هل أنت مستعد لتشعر وكأنك في بيتك؟",
        "demo_notice": "حسابات تجريبية للعرض — كلمة المرور لجميع الحسابات: Maskan2026!",
        "email": "البريد الإلكتروني",
        "password": "كلمة المرور",
        "confirm_password": "تأكيد كلمة المرور",
        "full_name": "الاسم الكامل",
        "phone": "رقم الهاتف",
        "remember_me": "تذكرني",
        "login_btn": "تسجيل الدخول إلى مسكن",
        "create_account": "إنشاء حساب جديد",
        "back_to_login": "العودة لتسجيل الدخول",
        "demo_access": "دخول تجريبي سريع",
        "demo_tenant": "مستأجر تجريبي (طالب)",
        "demo_host": "مُضيف تجريبي",
        "demo_admin": "مسؤول تجريبي",
        "language": "اللغة",
        "theme": "المظهر",
        "light": "كريمي دافئ",
        "dark": "إسبريسو داكن",
        "logout": "تسجيل الخروج",
        "reset_demo": "إعادة ضبط البيانات",
        "notifications": "الإشعارات",
        "search_placeholder": "ابحث بالمدينة أو الحي أو العنوان...",
        "search_btn": "بحث",
        "clear_filters": "مسح الفلاتر",
        "egp_month": "ج.م / شهر",
        "egp": "ج.م",
        "bedrooms": "غرف النوم",
        "bathrooms": "الحمامات",
        "beds": "الأسِرّة",
        "furnished": "مفروش",
        "unfurnished": "غير مفروش",
        "any": "الكل",
        "verified": "موثق",
        "pending": "قيد المراجعة",
        "rejected": "مرفوض",
        "published": "منشور",
        "unpublished": "غير منشور",
        "draft": "مسودة",
        "available": "متاح",
        "occupied": "محجوز",
        "unavailable": "غير متاح",
        "match_score": "التوافق",
        "view_details": "عرض التفاصيل",
        "favorite": "حفظ",
        "favorited": "محفوظ",
        "compare": "مقارنة",
        "compared": "في المقارنة",
        # Navigation
        "nav_home": "الرئيسية",
        "nav_find": "ابحث عن سكن",
        "nav_compare": "مقارنة العقارات",
        "nav_favorites": "المفضلة",
        "nav_requests": "طلبات الإيجار",
        "nav_preferences": "تفضيلات السكن",
        "nav_profile": "الملف والإعدادات",
        "nav_host_dash": "لوحة المضيف",
        "nav_host_add": "إضافة عقار",
        "nav_host_manage": "إدارة العقارات",
        "nav_host_requests": "الطلبات الواردة",
        "nav_admin_dash": "لوحة المسؤول",
        "nav_admin_users": "إدارة المستخدمين",
        "nav_admin_props": "التحقق من العقارات",
        # Roles & Subtypes
        "tenant": "مستأجر",
        "host": "مُضيف",
        "admin": "مسؤول النظام",
        "student": "طالب",
        "worker": "موظف / محترف",
        "foreign_guest": "ضيف أجنبي",
        # AI Assistant
        "ai_title": "المساعد الذكي للسكن",
        "ai_subtitle": "اكتب ما تبحث عنه بالعربية أو الإنجليزية (مثال: غرفة مفروشة قرب جامعة بنها بميزانية 4000 جنيه).",
        "ai_ask": "اسأل المساعد",
        "ai_generate_desc": "توليد وصف بالذكاء الاصطناعي",
        "ai_suggestions": "نصائح تحسين الإعلان",
        "ai_explain_match": "شرح نسبة التوافق",
    },
}

CITY_AR: Dict[str, str] = {
    "Benha": "بنها",
    "Cairo": "القاهرة",
    "Giza": "الجيزة",
    "Alexandria": "الإسكندرية",
}

TYPE_AR: Dict[str, str] = {
    "Private Apartment": "شقة خاصة",
    "Shared Accommodation": "سكن مشترك",
    "Private Room": "غرفة خاصة",
    "Studio": "ستوديو",
    "Individual Bed": "سرير فردي",
    "Host Family": "إقامة مع عائلة",
}


def t(lang: str, key: str) -> str:
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, TRANSLATIONS["en"].get(key, key))


def localize_city(city: str, lang: str) -> str:
    return CITY_AR.get(city, city) if lang == "ar" else city


def localize_type(ptype: str, lang: str) -> str:
    return TYPE_AR.get(ptype, ptype) if lang == "ar" else ptype


# ----------------------------------------------------------------------
# OOP Domain Entities
# ----------------------------------------------------------------------
@dataclass
class ServiceResult:
    ok: bool
    message: str
    data: Any = None


@dataclass
class User:
    id: int
    full_name: str
    email: str
    phone: str
    password: str
    role: str
    subtype: Optional[str]
    status: str
    university: str = ""
    major: str = ""
    workplace: str = ""
    nationality: str = ""
    preferred_language: str = "en"
    bio: str = ""
    created_at: str = ""

    @classmethod
    def from_dict(cls, row: Dict[str, Any]) -> "User":
        return cls(
            id=int(row["id"]),
            full_name=row["full_name"],
            email=row["email"],
            phone=row["phone"],
            password=row["password"],
            role=row["role"],
            subtype=row.get("subtype"),
            status=row["status"],
            university=row.get("university", "") or "",
            major=row.get("major", "") or "",
            workplace=row.get("workplace", "") or "",
            nationality=row.get("nationality", "") or "",
            preferred_language=row.get("preferred_language", "en") or "en",
            bio=row.get("bio", "") or "",
            created_at=row.get("created_at", "") or "",
        )


@dataclass
class TenantPreferences:
    user_id: int
    preferred_city: str = ""
    preferred_neighborhood: str = ""
    min_budget: int = 1500
    max_budget: int = 8000
    property_types: List[str] = field(default_factory=list)
    furnishing: str = "any"
    bedrooms: int = 1
    bathrooms: int = 1
    stay_duration: str = "Academic Year (9 months)"
    distance_preference: str = "Walking distance (< 15 min)"
    facilities: List[str] = field(default_factory=list)
    university: str = ""
    university_distance: str = ""
    workplace: str = ""
    workplace_distance: str = ""
    nationality: str = ""
    preferred_language: str = "en"
    onboarding_completed: bool = False

    @classmethod
    def from_dict(cls, row: Dict[str, Any]) -> "TenantPreferences":
        return cls(
            user_id=int(row["user_id"]),
            preferred_city=row.get("preferred_city", "") or "",
            preferred_neighborhood=row.get("preferred_neighborhood", "") or "",
            min_budget=int(row.get("min_budget", 1500)),
            max_budget=int(row.get("max_budget", 8000)),
            property_types=json.loads(row.get("property_types_json") or "[]"),
            furnishing=row.get("furnishing", "any") or "any",
            bedrooms=int(row.get("bedrooms", 1)),
            bathrooms=int(row.get("bathrooms", 1)),
            stay_duration=row.get("stay_duration", "Academic Year (9 months)") or "Academic Year (9 months)",
            distance_preference=row.get("distance_preference", "Any") or "Any",
            facilities=json.loads(row.get("facilities_json") or "[]"),
            university=row.get("university", "") or "",
            university_distance=row.get("university_distance", "") or "",
            workplace=row.get("workplace", "") or "",
            workplace_distance=row.get("workplace_distance", "") or "",
            nationality=row.get("nationality", "") or "",
            preferred_language=row.get("preferred_language", "en") or "en",
            onboarding_completed=bool(row.get("onboarding_completed", 0)),
        )


@dataclass
class PropertyImage:
    id: int
    property_id: int
    image_path: str
    is_primary: bool
    caption: str = ""


@dataclass
class Property:
    id: int
    host_id: int
    title: str
    title_ar: str
    description: str
    description_ar: str
    property_type: str
    city: str
    neighborhood: str
    address: str
    monthly_rent: int
    deposit: int
    utilities: str
    contract_type: str
    bedrooms: int
    bathrooms: int
    beds: int
    furnishing: str
    available_date: str
    stay_duration_min: str
    distance_note: str
    facilities: List[str]
    house_rules: List[str]
    shared_details: Optional[Dict[str, Any]]
    host_family_details: Optional[Dict[str, Any]]
    architectural_code: str
    verification_status: str
    rejection_reason: str
    publication_status: str
    availability_status: str
    created_at: str
    images: List[PropertyImage] = field(default_factory=list)
    host_name: str = ""
    host_phone: str = ""
    host_email: str = ""
    host_bio: str = ""

    @classmethod
    def from_dict(cls, row: Dict[str, Any]) -> "Property":
        imgs = [
            PropertyImage(
                id=int(i["id"]),
                property_id=int(i["property_id"]),
                image_path=i["image_path"],
                is_primary=bool(i["is_primary"]),
                caption=i.get("caption", "") or "",
            )
            for i in row.get("images", [])
        ]
        host = row.get("host") or {}
        return cls(
            id=int(row["id"]),
            host_id=int(row["host_id"]),
            title=row["title"],
            title_ar=row.get("title_ar", "") or row["title"],
            description=row["description"],
            description_ar=row.get("description_ar", "") or row["description"],
            property_type=row["property_type"],
            city=row["city"],
            neighborhood=row["neighborhood"],
            address=row["address"],
            monthly_rent=int(row["monthly_rent"]),
            deposit=int(row.get("deposit", 0)),
            utilities=row.get("utilities", "") or "",
            contract_type=row.get("contract_type", "") or "",
            bedrooms=int(row.get("bedrooms", 1)),
            bathrooms=int(row.get("bathrooms", 1)),
            beds=int(row.get("beds", 1)),
            furnishing=row["furnishing"],
            available_date=row["available_date"],
            stay_duration_min=row.get("stay_duration_min", "3 months") or "3 months",
            distance_note=row.get("distance_note", "") or "",
            facilities=json.loads(row.get("facilities_json") or "[]"),
            house_rules=json.loads(row.get("house_rules_json") or "[]"),
            shared_details=json.loads(row["shared_details_json"]) if row.get("shared_details_json") else None,
            host_family_details=json.loads(row["host_family_details_json"]) if row.get("host_family_details_json") else None,
            architectural_code=row.get("architectural_code", "") or f"ARCH-{row['id']:02d}",
            verification_status=row["verification_status"],
            rejection_reason=row.get("rejection_reason", "") or "",
            publication_status=row["publication_status"],
            availability_status=row["availability_status"],
            created_at=row.get("created_at", "") or "",
            images=imgs,
            host_name=host.get("full_name", "Host"),
            host_phone=host.get("phone", ""),
            host_email=host.get("email", ""),
            host_bio=host.get("bio", "") or "",
        )

    def display_title(self, lang: str) -> str:
        return self.title_ar if lang == "ar" and self.title_ar.strip() else self.title

    def display_description(self, lang: str) -> str:
        return self.description_ar if lang == "ar" and self.description_ar.strip() else self.description

    def primary_image_path(self) -> Optional[str]:
        for img in self.images:
            if img.is_primary:
                return img.image_path
        return self.images[0].image_path if self.images else None

    def is_publicly_visible(self) -> bool:
        """Business Rule 8: Rejected, draft, or unpublished listings never appear in public search."""
        return self.publication_status == "published" and self.verification_status != "rejected"


@dataclass
class RentalRequest:
    id: int
    property_id: int
    tenant_id: int
    host_id: int
    move_in_date: str
    stay_duration: str
    message: str
    status: str
    created_at: str
    property_title: str = ""
    property_title_ar: str = ""
    property_city: str = ""
    property_neighborhood: str = ""
    property_rent: int = 0
    property_availability: str = "available"
    tenant_name: str = ""
    tenant_email: str = ""
    tenant_phone: str = ""
    tenant_subtype: Optional[str] = None
    tenant_university: str = ""
    tenant_workplace: str = ""
    tenant_nationality: str = ""
    host_name: str = ""
    host_phone: str = ""

    @classmethod
    def from_dict(cls, row: Dict[str, Any]) -> "RentalRequest":
        return cls(
            id=int(row["id"]),
            property_id=int(row["property_id"]),
            tenant_id=int(row["tenant_id"]),
            host_id=int(row["host_id"]),
            move_in_date=row["move_in_date"],
            stay_duration=row["stay_duration"],
            message=row.get("message", "") or "",
            status=row["status"],
            created_at=row["created_at"],
            property_title=row.get("property_title", ""),
            property_title_ar=row.get("property_title_ar", ""),
            property_city=row.get("property_city", ""),
            property_neighborhood=row.get("property_neighborhood", ""),
            property_rent=int(row.get("property_rent", 0)),
            property_availability=row.get("property_availability", "available"),
            tenant_name=row.get("tenant_name", ""),
            tenant_email=row.get("tenant_email", ""),
            tenant_phone=row.get("tenant_phone", ""),
            tenant_subtype=row.get("tenant_subtype"),
            tenant_university=row.get("tenant_university", "") or "",
            tenant_workplace=row.get("tenant_workplace", "") or "",
            tenant_nationality=row.get("tenant_nationality", "") or "",
            host_name=row.get("host_name", ""),
            host_phone=row.get("host_phone", ""),
        )


@dataclass
class MatchFactor:
    key: str
    label_en: str
    label_ar: str
    score: float
    max_score: float
    reason_en: str
    reason_ar: str


@dataclass
class MatchBreakdown:
    total: int
    has_preferences: bool
    factors: List[MatchFactor]
    summary_en: str
    summary_ar: str


# ----------------------------------------------------------------------
# Deterministic Match Score Calculator
# ----------------------------------------------------------------------
class MatchScorer:
    """
    Deterministic Match Score Engine:
      - Budget compatibility: 35%
      - Location compatibility: 30%
      - Property type compatibility: 15%
      - Furnishing compatibility: 10%
      - Facilities & other preferences: 10%
    Handles missing preferences fairly by normalizing over configured criteria
    or returning a neutral baseline when onboarding has not been completed.
    """

    @staticmethod
    def calculate(prop: Property, prefs: Optional[TenantPreferences]) -> MatchBreakdown:
        if not prefs or (
            not prefs.onboarding_completed
            and not prefs.preferred_city
            and not prefs.property_types
            and not prefs.facilities
        ):
            return MatchBreakdown(
                total=70 if prop.verification_status == "verified" else 60,
                has_preferences=False,
                factors=[],
                summary_en="Complete your preferences for a personalized match score.",
                summary_ar="أكمل تفضيلاتك للحصول على نسبة توافق مخصصة لك.",
            )

        factors: List[MatchFactor] = []
        earned_weight = 0.0
        applicable_weight = 0.0

        # 1. Budget Compatibility (35%)
        applicable_weight += 35.0
        rent = prop.monthly_rent
        min_b = max(0, prefs.min_budget)
        max_b = max(min_b, prefs.max_budget)
        if min_b <= rent <= max_b:
            b_score = 35.0
            b_en = f"Within your {min_b:,}–{max_b:,} EGP budget"
            b_ar = f"ضمن ميزانيتك ({min_b:,}–{max_b:,} ج.م)"
        elif rent < min_b:
            b_score = 32.0
            b_en = f"Below your minimum budget ({rent:,} EGP saves money)"
            b_ar = f"أقل من الحد الأدنى لميزانيتك ({rent:,} ج.م)"
        else:
            over_ratio = (rent - max_b) / max(1, max_b)
            b_score = max(0.0, round(35.0 * (1.0 - min(1.0, over_ratio / 0.5)), 1))
            b_en = f"{rent - max_b:,} EGP above your {max_b:,} EGP cap"
            b_ar = f"أعلى من حد ميزانيتك بـ {rent - max_b:,} ج.م"
        earned_weight += b_score
        factors.append(MatchFactor("budget", "Budget", "الميزانية", b_score, 35.0, b_en, b_ar))

        # 2. Location Compatibility (30%)
        if prefs.preferred_city.strip():
            applicable_weight += 30.0
            city_match = prop.city.lower() == prefs.preferred_city.strip().lower()
            neigh_pref = prefs.preferred_neighborhood.strip().lower()
            neigh_match = bool(neigh_pref and neigh_pref in prop.neighborhood.lower())
            if city_match and (neigh_match or not neigh_pref):
                l_score = 30.0
                l_en = f"Matches {prop.city} ({prop.neighborhood})"
                l_ar = f"يطابق موقعك المفضل في {localize_city(prop.city, 'ar')}"
            elif city_match:
                l_score = 22.0
                l_en = f"In {prop.city} (different neighborhood: {prop.neighborhood})"
                l_ar = f"في {localize_city(prop.city, 'ar')} (حي {prop.neighborhood})"
            else:
                l_score = 0.0
                l_en = f"Located in {prop.city} instead of {prefs.preferred_city}"
                l_ar = f"يقع في {localize_city(prop.city, 'ar')} بدلاً من {localize_city(prefs.preferred_city, 'ar')}"
            earned_weight += l_score
            factors.append(MatchFactor("location", "Location", "الموقع", l_score, 30.0, l_en, l_ar))

        # 3. Property Type Compatibility (15%)
        if prefs.property_types:
            applicable_weight += 15.0
            if prop.property_type in prefs.property_types:
                t_score = 15.0
                t_en = f"Matches preferred type ({prop.property_type})"
                t_ar = f"يطابق نوع السكن المطلوب ({localize_type(prop.property_type, 'ar')})"
            else:
                t_score = 3.0
                t_en = f"{prop.property_type} differs from preferred types"
                t_ar = f"النوع ({localize_type(prop.property_type, 'ar')}) مختلف عن المفضل"
            earned_weight += t_score
            factors.append(MatchFactor("type", "Property Type", "نوع السكن", t_score, 15.0, t_en, t_ar))

        # 4. Furnishing Compatibility (10%)
        applicable_weight += 10.0
        if prefs.furnishing == "any" or prop.furnishing == prefs.furnishing:
            f_score = 10.0
            f_en = f"Matches furnishing ({prop.furnishing})"
            f_ar = f"يطابق حالة الفرش ({t('ar', prop.furnishing)})"
        else:
            f_score = 0.0
            f_en = f"Property is {prop.furnishing}; preferred {prefs.furnishing}"
            f_ar = f"العقار {t('ar', prop.furnishing)} والمطلوب {t('ar', prefs.furnishing)}"
        earned_weight += f_score
        factors.append(MatchFactor("furnishing", "Furnishing", "الأثاث", f_score, 10.0, f_en, f_ar))

        # 5. Facilities & Bedroom Compatibility (10%)
        applicable_weight += 10.0
        fac_ratio = 1.0
        if prefs.facilities:
            matched_fac = sum(1 for f in prefs.facilities if f in prop.facilities)
            fac_ratio = matched_fac / len(prefs.facilities)
        bed_ok = prop.bedrooms >= max(1, prefs.bedrooms)
        fac_score = round((fac_ratio * 7.0) + (3.0 if bed_ok else 1.0), 1)
        earned_weight += fac_score
        if prefs.facilities:
            matched_cnt = sum(1 for f in prefs.facilities if f in prop.facilities)
            o_en = f"{matched_cnt}/{len(prefs.facilities)} preferred facilities + {prop.bedrooms} bd"
            o_ar = f"توافق {matched_cnt}/{len(prefs.facilities)} من المرافق و{prop.bedrooms} غرف"
        else:
            o_en = f"{prop.bedrooms} bedroom(s), {prop.bathrooms} bathroom(s)"
            o_ar = f"{prop.bedrooms} غرفة نوم و{prop.bathrooms} حمام"
        factors.append(MatchFactor("facilities", "Facilities & Rooms", "المرافق والغرف", fac_score, 10.0, o_en, o_ar))

        total = int(round((earned_weight / max(1.0, applicable_weight)) * 100))
        total = max(0, min(100, total))

        strongest = sorted(factors, key=lambda x: x.score / max(1.0, x.max_score), reverse=True)[:2]
        summary_en = " · ".join(f.reason_en for f in strongest)
        summary_ar = " · ".join(f.reason_ar for f in strongest)

        return MatchBreakdown(
            total=total,
            has_preferences=True,
            factors=factors,
            summary_en=summary_en,
            summary_ar=summary_ar,
        )


# ----------------------------------------------------------------------
# Gemini AI Service (Optional Enhancement with Safe Local Fallbacks)
# ----------------------------------------------------------------------
class AiAssistantService:
    """
    Calls Gemini API securely via environment variable GEMINI_API_KEY.
    Never crashes if API key is missing or network fails; provides local deterministic fallback.
    """

    MODEL = "gemini-4-hydrogen"

    @staticmethod
    def is_configured() -> bool:
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        return bool(key and key != "MY_GEMINI_API_KEY")

    @classmethod
    def _call_gemini(cls, prompt: str, system_instruction: str, json_mode: bool = False) -> Tuple[bool, str]:
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key or api_key == "MY_GEMINI_API_KEY":
            return False, "GEMINI_API_KEY not configured"

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{cls.MODEL}:generateContent"
        payload: Dict[str, Any] = {
            "system_instruction": {"parts": [{"text": system_instruction}]},
            "contents": [{"parts": [{"text": prompt}]}],
        }
        if json_mode:
            payload["generationConfig"] = {"responseMimeType": "application/json"}

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
                "User-Agent": "aistudio-build",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=18) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                candidates = data.get("candidates") or []
                if not candidates:
                    return False, "No response candidates returned"
                parts = candidates[0].get("content", {}).get("parts", [])
                text = "".join(p.get("text", "") for p in parts).strip()
                return (True, text) if text else (False, "Empty response")
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as exc:
            return False, str(exc)

    @classmethod
    def smart_search(
        cls,
        query: str,
        properties: List[Property],
        lang: str,
    ) -> Dict[str, Any]:
        catalog = [
            {
                "id": p.id,
                "title": p.display_title(lang),
                "city": p.city,
                "neighborhood": p.neighborhood,
                "property_type": p.property_type,
                "monthly_rent": p.monthly_rent,
                "furnishing": p.furnishing,
                "bedrooms": p.bedrooms,
                "facilities": p.facilities,
                "distance_note": p.distance_note,
                "availability": p.availability_status,
                "verified": p.verification_status,
            }
            for p in properties
            if p.is_publicly_visible()
        ]

        if cls.is_configured() and catalog:
            sys_prompt = (
                "You are MASKAN's Smart Accommodation Assistant in Egypt. "
                "Extract budget (number in EGP), city, property_type, and furnishing from the user query. "
                "Match ONLY from the provided `catalog` list—NEVER invent properties. "
                "Return JSON strictly matching: "
                '{"extracted": {"max_budget": int_or_0, "city": str, "property_type": str, "furnishing": str}, '
                '"matched_ids": [int], "reasons": {"<id>": str}, "reply": str}. '
                f"Respond in {'Arabic' if lang == 'ar' else 'English'}."
            )
            ok, raw = cls._call_gemini(
                json.dumps({"query": query, "catalog": catalog}, ensure_ascii=False),
                sys_prompt,
                json_mode=True,
            )
            if ok:
                try:
                    parsed = json.loads(raw)
                    valid_ids = {p["id"] for p in catalog}
                    matched = [int(pid) for pid in parsed.get("matched_ids", []) if int(pid) in valid_ids]
                    return {
                        "used_ai": True,
                        "fallback_notice": "",
                        "extracted": parsed.get("extracted", {}),
                        "matched_ids": matched[:5],
                        "reasons": parsed.get("reasons", {}),
                        "reply": parsed.get("reply", ""),
                    }
                except Exception:
                    pass

        # Deterministic Local Fallback (works 100% offline or when API unavailable)
        return cls._local_smart_search_fallback(query, properties, lang)

    @staticmethod
    def _local_smart_search_fallback(query: str, properties: List[Property], lang: str) -> Dict[str, Any]:
        q = query.lower()
        budget_match = re.search(r"(\d{3,6})", q.replace(",", ""))
        max_budget = int(budget_match.group(1)) if budget_match else 0

        city = ""
        city_map = {
            "benha": "Benha", "بنها": "Benha",
            "cairo": "Cairo", "القاهرة": "Cairo", "zamalek": "Cairo", "maadi": "Cairo", "heliopolis": "Cairo",
            "giza": "Giza", "الجيزة": "Giza", "dokki": "Giza", "mohandessin": "Giza",
            "alexandria": "Alexandria", "الاسكندرية": "Alexandria", "الإسكندرية": "Alexandria", "stanley": "Alexandria",
        }
        for k, v in city_map.items():
            if k in q:
                city = v
                break

        furnishing = ""
        if "unfurnished" in q or "غير مفروش" in q:
            furnishing = "unfurnished"
        elif "furnished" in q or "مفروش" in q:
            furnishing = "furnished"

        ptype = ""
        if "studio" in q or "ستوديو" in q:
            ptype = "Studio"
        elif "shared" in q or "مشترك" in q:
            ptype = "Shared Accommodation"
        elif "bed" in q or "سرير" in q:
            ptype = "Individual Bed"
        elif "family" in q or "عائلة" in q:
            ptype = "Host Family"
        elif "room" in q or "غرفة" in q:
            ptype = "Private Room"
        elif "apartment" in q or "flat" in q or "شقة" in q:
            ptype = "Private Apartment"

        scored: List[Tuple[int, Property, str]] = []
        for prop in properties:
            if not prop.is_publicly_visible() or prop.availability_status != "available":
                continue
            pts = 0
            reasons = []
            if city and prop.city.lower() == city.lower():
                pts += 4
                reasons.append(f"{prop.city} ({prop.neighborhood})")
            if max_budget > 0:
                if prop.monthly_rent <= max_budget:
                    pts += 4
                    reasons.append(f"{prop.monthly_rent:,} EGP ≤ {max_budget:,} EGP")
                elif prop.monthly_rent <= max_budget * 1.15:
                    pts += 1
            if furnishing and prop.furnishing == furnishing:
                pts += 2
                reasons.append(prop.furnishing)
            if ptype and prop.property_type == ptype:
                pts += 3
                reasons.append(prop.property_type)
            for token in re.findall(r"[a-zA-Z\u0600-\u06FF]{3,}", q):
                haystack = f"{prop.title} {prop.title_ar} {prop.neighborhood} {prop.distance_note} {' '.join(prop.facilities)}".lower()
                if token in haystack:
                    pts += 1
            if pts > 0 or (not city and not max_budget and not ptype and not furnishing):
                scored.append((pts, prop, " · ".join(reasons) if reasons else f"{prop.city}, {prop.monthly_rent:,} EGP"))

        scored.sort(key=lambda x: (-x[0], x[1].monthly_rent))
        top = scored[:4]
        matched_ids = [p.id for _, p, _ in top]
        reasons_map = {str(p.id): r for _, p, r in top}

        if lang == "ar":
            notice = "المساعد الذكي يعمل بوضع البحث المحلي حالياً (مفتاح Gemini غير مفعّل أو غير متاح)."
            reply = (
                f"تم العثور على {len(top)} عقار مطابق لمعاييرك"
                + (f" في {localize_city(city, 'ar')}" if city else "")
                + (f" بميزانية حتى {max_budget:,} ج.م" if max_budget else "")
                + "."
                if top
                else "لم يتم العثور على عقارات متاحة تطابق جميع هذه المعايير حالياً."
            )
        else:
            notice = "AI Assistant is using smart local dataset search (Gemini API key unavailable)."
            reply = (
                f"Found {len(top)} matching available listing(s)"
                + (f" in {city}" if city else "")
                + (f" within {max_budget:,} EGP" if max_budget else "")
                + "."
                if top
                else "No currently available listings matched all of those criteria. Try widening your budget or city."
            )

        return {
            "used_ai": False,
            "fallback_notice": notice,
            "extracted": {
                "max_budget": max_budget,
                "city": city,
                "property_type": ptype,
                "furnishing": furnishing,
            },
            "matched_ids": matched_ids,
            "reasons": reasons_map,
            "reply": reply,
        }

    @classmethod
    def explain_match(cls, prop: Property, breakdown: MatchBreakdown, lang: str) -> Tuple[bool, str]:
        if cls.is_configured():
            sys_prompt = (
                "Explain MASKAN's deterministic Match Score in 2-3 clear, friendly sentences. "
                "Do NOT invent or change the score. "
                f"Write in {'Arabic' if lang == 'ar' else 'English'}."
            )
            payload = {
                "property": prop.display_title(lang),
                "city": prop.city,
                "rent_egp": prop.monthly_rent,
                "deterministic_score": breakdown.total,
                "factors": [
                    {"factor": f.label_en, "score": f.score, "max": f.max_score, "reason": f.reason_en}
                    for f in breakdown.factors
                ],
            }
            ok, text = cls._call_gemini(json.dumps(payload, ensure_ascii=False), sys_prompt)
            if ok:
                return True, text

        # Fallback deterministic explanation
        if not breakdown.has_preferences:
            return False, (
                "أكمل تفضيلاتك في الملف الشخصي ليحسب النظام نسبة التوافق الدقيقة لك."
                if lang == "ar"
                else "Complete your tenant preferences so MASKAN can score budget, location, and room compatibility."
            )
        parts = [f.reason_ar if lang == "ar" else f.reason_en for f in breakdown.factors[:3]]
        prefix = (
            f"نسبة التوافق المحسوبة هي {breakdown.total}%: "
            if lang == "ar"
            else f"Calculated Match Score is {breakdown.total}%: "
        )
        return False, prefix + ("؛ ".join(parts) if lang == "ar" else "; ".join(parts)) + "."

    @classmethod
    def generate_property_description(cls, draft: Dict[str, Any], lang: str) -> Tuple[bool, str]:
        if cls.is_configured():
            sys_prompt = (
                "Write a trustworthy, concise 2-paragraph rental listing description for MASKAN Egypt "
                "using only the provided structured property attributes. Do not invent facts. "
                f"Write in {'Arabic' if lang == 'ar' else 'English'}."
            )
            ok, text = cls._call_gemini(json.dumps(draft, ensure_ascii=False), sys_prompt)
            if ok:
                return True, text

        fac_str = ", ".join(draft.get("facilities", [])[:5]) or ("essential amenities" if lang == "en" else "المرافق الأساسية")
        if lang == "ar":
            return False, (
                f"{draft.get('title_ar') or draft.get('title', 'وحدة سكنية')} في {draft.get('neighborhood', '')}، "
                f"{localize_city(draft.get('city', 'القاهرة'), 'ar')}. "
                f"عقار من نوع {localize_type(draft.get('property_type', 'Studio'), 'ar')} "
                f"({t('ar', draft.get('furnishing', 'furnished'))}) يضم {draft.get('bedrooms', 1)} غرفة نوم "
                f"و{draft.get('bathrooms', 1)} حمام بإيجار شهري {draft.get('monthly_rent', 0)} ج.م.\n\n"
                f"المميزات المتوفرة: {fac_str}. {draft.get('distance_note', '')}"
            ).strip()
        return False, (
            f"Well-kept {draft.get('furnishing', 'furnished')} {draft.get('property_type', 'residence')} located in "
            f"{draft.get('neighborhood', '')}, {draft.get('city', '')}. Offers {draft.get('bedrooms', 1)} bedroom(s), "
            f"{draft.get('bathrooms', 1)} bathroom(s), and transparent monthly rent of {draft.get('monthly_rent', 0)} EGP.\n\n"
            f"Includes {fac_str}. {draft.get('distance_note', '')} Ideal for tenants seeking verified, straightforward housing."
        ).strip()

    @classmethod
    def listing_suggestions(cls, draft: Dict[str, Any], lang: str) -> Tuple[bool, List[str]]:
        if cls.is_configured():
            sys_prompt = (
                "Audit this Egyptian rental property draft and return JSON: "
                '{"suggestions": [string, ...]} with 3 to 5 specific missing details or clarity tips. '
                f"Write in {'Arabic' if lang == 'ar' else 'English'}."
            )
            ok, raw = cls._call_gemini(json.dumps(draft, ensure_ascii=False), sys_prompt, json_mode=True)
            if ok:
                try:
                    items = json.loads(raw).get("suggestions", [])
                    if isinstance(items, list) and items:
                        return True, [str(x) for x in items[:5]]
                except Exception:
                    pass

        tips: List[str] = []
        if not str(draft.get("utilities", "")).strip():
            tips.append("وضح تفاصيل فواتير الكهرباء والمياه والإنترنت." if lang == "ar" else "Clarify which utilities (water, electricity, Wi-Fi) are included in rent.")
        if not str(draft.get("distance_note", "")).strip():
            tips.append("أضف المسافة لأقرب جامعة أو محطة مترو أو مقر عمل." if lang == "ar" else "Add walking or transit distance to the nearest university, metro, or landmark.")
        if len(draft.get("description", "")) < 60:
            tips.append("وسّع الوصف ليذكر الإضاءة والهدوء ومستوى الفرش." if lang == "ar" else "Expand the description with natural lighting, neighborhood feel, and furnishing details.")
        if not draft.get("house_rules"):
            tips.append("أضف قواعد السكن بوضوح لتجنب سوء التفاهم مع المستأجرين." if lang == "ar" else "Specify clear house rules (smoking, guests, quiet hours) to set expectations.")
        if not draft.get("images"):
            tips.append("أضف صورة واضحة واحدة على الأقل للغرفة أو المعيشة." if lang == "ar" else "Upload at least 1–3 bright photos of the bedroom, living area, and bathroom.")
        if not tips:
            tips.append("إعلانك مكتمل وواضح جداً وجاهز للنشر!" if lang == "ar" else "Your listing covers all key tenant decision details cleanly!")
        return False, tips


# ----------------------------------------------------------------------
# Application Business Logic Facade
# ----------------------------------------------------------------------
class MaskanService:
    """Central OOP service orchestrating validation, business rules, and SQLite persistence."""

    def __init__(self, db: Optional[DatabaseManager] = None) -> None:
        self.db = db or DatabaseManager()

    # ---------- Validation Helpers ----------
    @staticmethod
    def is_valid_email(email: str) -> bool:
        return bool(re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email.strip()))

    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        digits = re.sub(r"\D", "", phone)
        return 10 <= len(digits) <= 15

    # ---------- Authentication & Users ----------
    def login(self, email: str, password: str) -> ServiceResult:
        if not email.strip() or not password:
            return ServiceResult(False, "Email and password are required.")
        row = self.db.get_user_by_email(email)
        if not row or row["password"] != password:
            return ServiceResult(False, "Invalid email or password.")
        if row["status"] != "active":
            return ServiceResult(False, "This account has been deactivated by an administrator.")
        return ServiceResult(True, "Welcome back to MASKAN.", User.from_dict(row))

    def register(self, payload: Dict[str, Any]) -> ServiceResult:
        full_name = payload.get("full_name", "").strip()
        email = payload.get("email", "").strip().lower()
        phone = payload.get("phone", "").strip()
        password = payload.get("password", "")
        confirm_password = payload.get("confirm_password", "")
        role = payload.get("role", "tenant")
        subtype = payload.get("subtype")

        # Business Rule 6: Normal registration must never allow Admin creation
        if role not in ("tenant", "host"):
            return ServiceResult(False, "Registration is only permitted for Tenant or Host accounts.")
        if len(full_name) < 3:
            return ServiceResult(False, "Full name must be at least 3 characters.")
        if not self.is_valid_email(email):
            return ServiceResult(False, "Please enter a valid email address.")
        if not self.is_valid_phone(phone):
            return ServiceResult(False, "Please enter a valid phone number (10–15 digits).")
        if len(password) < 6:
            return ServiceResult(False, "Password must be at least 6 characters.")
        if password != confirm_password:
            return ServiceResult(False, "Password confirmation does not match.")
        if self.db.get_user_by_email(email):
            return ServiceResult(False, "An account with this email already exists.")
        if role == "tenant" and subtype not in ("student", "worker", "foreign_guest"):
            return ServiceResult(False, "Please select your tenant type (Student, Worker, or Foreign Guest).")

        user_id = self.db.create_user(
            {
                "full_name": full_name,
                "email": email,
                "phone": phone,
                "password": password,
                "role": role,
                "subtype": subtype if role == "tenant" else None,
                "status": "active",
                "university": payload.get("university", "").strip(),
                "major": payload.get("major", "").strip(),
                "workplace": payload.get("workplace", "").strip(),
                "nationality": payload.get("nationality", "").strip(),
                "preferred_language": payload.get("preferred_language", "en"),
            }
        )
        if role == "tenant":
            self.db.upsert_tenant_preferences(
                user_id,
                {
                    "university": payload.get("university", "").strip(),
                    "workplace": payload.get("workplace", "").strip(),
                    "nationality": payload.get("nationality", "").strip(),
                    "preferred_language": payload.get("preferred_language", "en"),
                    "onboarding_completed": False,
                },
            )
        user = User.from_dict(self.db.get_user_by_id(user_id))
        return ServiceResult(True, "Account created successfully.", user)

    def get_user(self, user_id: int) -> Optional[User]:
        row = self.db.get_user_by_id(user_id)
        return User.from_dict(row) if row else None

    def update_profile(self, user_id: int, fields: Dict[str, Any]) -> ServiceResult:
        if "full_name" in fields and len(fields["full_name"].strip()) < 3:
            return ServiceResult(False, "Full name must be at least 3 characters.")
        if "phone" in fields and not self.is_valid_phone(fields["phone"]):
            return ServiceResult(False, "Please enter a valid phone number.")
        self.db.update_user(user_id, fields)
        return ServiceResult(True, "Profile updated.", self.get_user(user_id))

    def change_password(self, user_id: int, current_pw: str, new_pw: str, confirm_pw: str) -> ServiceResult:
        user = self.get_user(user_id)
        if not user:
            return ServiceResult(False, "User not found.")
        if user.password != current_pw:
            return ServiceResult(False, "Current password is incorrect.")
        if len(new_pw) < 6:
            return ServiceResult(False, "New password must be at least 6 characters.")
        if new_pw != confirm_pw:
            return ServiceResult(False, "New password confirmation does not match.")
        self.db.update_user(user_id, {"password": new_pw})
        return ServiceResult(True, "Password updated successfully.")

    # ---------- Preferences ----------
    def get_preferences(self, user_id: int) -> TenantPreferences:
        row = self.db.get_tenant_preferences(user_id)
        return TenantPreferences.from_dict(row) if row else TenantPreferences(user_id=user_id)

    def save_preferences(self, user_id: int, data: Dict[str, Any]) -> ServiceResult:
        min_b = int(data.get("min_budget", 0) or 0)
        max_b = int(data.get("max_budget", 0) or 0)
        if min_b < 0 or max_b <= 0 or min_b > max_b:
            return ServiceResult(False, "Maximum budget must be greater than or equal to minimum budget.")
        self.db.upsert_tenant_preferences(user_id, data)
        # Sync conditional subtype fields on user record too
        user_sync = {}
        for k in ("university", "workplace", "nationality", "preferred_language"):
            if k in data and data[k]:
                user_sync[k] = data[k]
        if user_sync:
            self.db.update_user(user_id, user_sync)
        return ServiceResult(True, "Preferences saved.", self.get_preferences(user_id))

    # ---------- Properties & Discovery ----------
    def list_all_properties(self) -> List[Property]:
        return [Property.from_dict(r) for r in self.db.list_properties()]

    def get_property(self, property_id: int) -> Optional[Property]:
        row = self.db.get_property_by_id(property_id)
        return Property.from_dict(row) if row else None

    def discover_properties(
        self,
        prefs: Optional[TenantPreferences],
        filters: Dict[str, Any],
    ) -> List[Tuple[Property, MatchBreakdown]]:
        props = self.list_all_properties()
        search = filters.get("search", "").strip().lower()
        city = filters.get("city", "All")
        neighborhood = filters.get("neighborhood", "All")
        min_rent = int(filters.get("min_rent") or 0)
        max_rent = int(filters.get("max_rent") or 0)
        ptype = filters.get("property_type", "All")
        bedrooms = int(filters.get("bedrooms") or 0)
        bathrooms = int(filters.get("bathrooms") or 0)
        furnishing = filters.get("furnishing", "All")
        verified_only = bool(filters.get("verified_only", False))
        available_only = bool(filters.get("available_only", False))
        facilities = filters.get("facilities") or []
        distance_pref = filters.get("distance_preference", "Any")
        stay_dur = filters.get("stay_duration", "Any")
        sort_by = filters.get("sort_by", "best_match")

        results: List[Tuple[Property, MatchBreakdown]] = []
        for prop in props:
            # Business Rule 8: rejected / draft / unpublished hidden from public discovery
            if not prop.is_publicly_visible():
                continue
            if search:
                blob = f"{prop.title} {prop.title_ar} {prop.city} {prop.neighborhood} {prop.address} {prop.description}".lower()
                if search not in blob:
                    continue
            if city and city != "All" and prop.city.lower() != city.lower():
                continue
            if neighborhood and neighborhood != "All" and prop.neighborhood.lower() != neighborhood.lower():
                continue
            if min_rent > 0 and prop.monthly_rent < min_rent:
                continue
            if max_rent > 0 and prop.monthly_rent > max_rent:
                continue
            if ptype and ptype != "All" and prop.property_type != ptype:
                continue
            if bedrooms > 0 and prop.bedrooms < bedrooms:
                continue
            if bathrooms > 0 and prop.bathrooms < bathrooms:
                continue
            if furnishing and furnishing != "All" and prop.furnishing != furnishing.lower():
                continue
            if verified_only and prop.verification_status != "verified":
                continue
            if available_only and prop.availability_status != "available":
                continue
            if facilities and not all(f in prop.facilities for f in facilities):
                continue
            if distance_pref and distance_pref != "Any":
                if "walking" in distance_pref.lower() and "walk" not in prop.distance_note.lower() and "min" not in prop.distance_note.lower():
                    continue
            if stay_dur and stay_dur != "Any":
                # Simple compatibility check
                if "1 month" in stay_dur and "12 month" in prop.stay_duration_min.lower():
                    continue

            breakdown = MatchScorer.calculate(prop, prefs)
            results.append((prop, breakdown))

        if sort_by == "lowest_price":
            results.sort(key=lambda item: item[0].monthly_rent)
        elif sort_by == "highest_price":
            results.sort(key=lambda item: -item[0].monthly_rent)
        elif sort_by == "recently_added":
            results.sort(key=lambda item: (item[0].created_at, item[0].id), reverse=True)
        else:  # best_match
            results.sort(key=lambda item: (-item[1].total, item[0].monthly_rent))

        return results

    def save_property(
        self,
        actor: User,
        data: Dict[str, Any],
        images: List[Dict[str, Any]],
        property_id: Optional[int] = None,
    ) -> ServiceResult:
        if actor.role not in ("host", "admin"):
            return ServiceResult(False, "Only Hosts can create or edit accommodation listings.")

        # Business Rule 7: Host cannot modify another host's property
        if property_id is not None:
            existing = self.get_property(property_id)
            if not existing:
                return ServiceResult(False, "Property not found.")
            if actor.role == "host" and existing.host_id != actor.id:
                return ServiceResult(False, "You cannot modify another host's property.")

        pub_status = data.get("publication_status", "published")
        # Business Rule 4: Property cannot be published without required information
        if pub_status == "published":
            required = [
                ("title", "Property title"),
                ("description", "Property description"),
                ("property_type", "Property type"),
                ("city", "City"),
                ("neighborhood", "Neighborhood"),
                ("address", "Full address"),
                ("available_date", "Available date"),
            ]
            for key, label in required:
                if not str(data.get(key, "")).strip():
                    return ServiceResult(False, f"{label} is required before publishing.")
            try:
                rent = int(data.get("monthly_rent", 0))
            except ValueError:
                rent = 0
            if rent <= 0:
                return ServiceResult(False, "Monthly rent must be greater than 0 EGP.")
            if data.get("property_type") == "Shared Accommodation":
                sd = data.get("shared_details") or {}
                if int(sd.get("availableBeds", 0) or 0) <= 0:
                    return ServiceResult(False, "Available beds must be at least 1 for Shared Accommodation.")
            if data.get("property_type") == "Host Family":
                hfd = data.get("host_family_details") or {}
                if not str(hfd.get("privateRoomDetails", "")).strip():
                    return ServiceResult(False, "Private room details are required for Host Family listings.")

        clean_data = dict(data)
        clean_data["host_id"] = actor.id
        # New listings default to pending verification
        if property_id is None:
            clean_data["verification_status"] = "pending"
            new_id = self.db.create_property(clean_data, images)
            # Notify admin(s)
            for adm in self.db.list_users(role="admin"):
                self.db.add_notification(
                    int(adm["id"]),
                    "New Listing Pending Verification",
                    "إعلان جديد بانتظار المراجعة",
                    f"{actor.full_name} submitted '{clean_data['title']}'.",
                    f"أضاف {actor.full_name} إعلان '{clean_data['title']}'.",
                )
            return ServiceResult(True, "Property saved successfully (Pending Admin verification).", self.get_property(new_id))

        self.db.update_property(property_id, clean_data, images)
        return ServiceResult(True, "Property updated successfully.", self.get_property(property_id))

    def delete_property(self, actor: User, property_id: int) -> ServiceResult:
        prop = self.get_property(property_id)
        if not prop:
            return ServiceResult(False, "Property not found.")
        if actor.role == "host" and prop.host_id != actor.id:
            return ServiceResult(False, "You cannot delete another host's property.")
        if actor.role not in ("host", "admin"):
            return ServiceResult(False, "Unauthorized action.")
        self.db.delete_property(property_id)
        return ServiceResult(True, "Property deleted.")

    def toggle_availability(self, actor: User, property_id: int) -> ServiceResult:
        prop = self.get_property(property_id)
        if not prop:
            return ServiceResult(False, "Property not found.")
        if actor.role == "host" and prop.host_id != actor.id:
            return ServiceResult(False, "You cannot modify another host's property.")
        next_status = "unavailable" if prop.availability_status == "available" else "available"
        self.db.update_property(property_id, {"availability_status": next_status})
        return ServiceResult(True, f"Availability changed to {next_status}.", next_status)

    # ---------- Favorites ----------
    def get_favorite_ids(self, user_id: int) -> List[int]:
        return self.db.list_favorites(user_id)

    def toggle_favorite(self, user_id: int, property_id: int) -> ServiceResult:
        favs = self.db.list_favorites(user_id)
        if property_id in favs:
            self.db.remove_favorite(user_id, property_id)
            return ServiceResult(True, "Removed from favorites.", False)
        # Business Rule 5: Prevent duplicate favorites
        self.db.add_favorite(user_id, property_id)
        return ServiceResult(True, "Saved to favorites.", True)

    # ---------- Rental Requests ----------
    def submit_rental_request(
        self,
        tenant: User,
        property_id: int,
        move_in_date: str,
        stay_duration: str,
        message: str,
    ) -> ServiceResult:
        if tenant.role != "tenant":
            return ServiceResult(False, "Only Tenant accounts can submit rental requests.")
        prop = self.get_property(property_id)
        if not prop:
            return ServiceResult(False, "Property not found.")
        # Business Rule 1: Tenant cannot request an unavailable property
        if prop.availability_status != "available":
            return ServiceResult(False, "This property is currently unavailable for new rental requests.")
        if not prop.is_publicly_visible():
            return ServiceResult(False, "This listing is not published for requests.")
        if not move_in_date.strip():
            return ServiceResult(False, "Desired move-in date is required.")
        try:
            datetime.strptime(move_in_date.strip(), "%Y-%m-%d")
        except ValueError:
            return ServiceResult(False, "Move-in date must use YYYY-MM-DD format.")
        if not stay_duration.strip():
            return ServiceResult(False, "Expected stay duration is required.")

        existing = self.db.list_rental_requests(tenant_id=tenant.id, property_id=property_id)
        if any(r["status"] == "pending" for r in existing):
            return ServiceResult(False, "You already have a pending request for this property.")

        req_id = self.db.create_rental_request(
            {
                "property_id": prop.id,
                "tenant_id": tenant.id,
                "host_id": prop.host_id,
                "move_in_date": move_in_date.strip(),
                "stay_duration": stay_duration.strip(),
                "message": message.strip(),
            }
        )
        self.db.add_notification(
            prop.host_id,
            "New Rental Request",
            "طلب إيجار جديد",
            f"{tenant.full_name} requested '{prop.title}'.",
            f"أرسل {tenant.full_name} طلب إيجار لعقار '{prop.title_ar or prop.title}'.",
        )
        return ServiceResult(True, "Rental request submitted successfully.", req_id)

    def cancel_rental_request(self, tenant: User, request_id: int) -> ServiceResult:
        req = self.db.get_rental_request_by_id(request_id)
        if not req or int(req["tenant_id"]) != tenant.id:
            return ServiceResult(False, "Rental request not found.")
        if req["status"] != "pending":
            return ServiceResult(False, "Only pending requests can be cancelled.")
        self.db.update_rental_request_status(request_id, "cancelled")
        return ServiceResult(True, "Rental request cancelled.")

    def respond_to_request(self, host: User, request_id: int, decision: str) -> ServiceResult:
        if decision not in ("accepted", "rejected"):
            return ServiceResult(False, "Invalid decision.")
        req = self.db.get_rental_request_by_id(request_id)
        if not req or int(req["host_id"]) != host.id:
            return ServiceResult(False, "Request not found for your listings.")
        if req["status"] != "pending":
            return ServiceResult(False, "This request has already been processed.")

        prop = self.get_property(int(req["property_id"]))
        if not prop:
            return ServiceResult(False, "Property not found.")

        if decision == "accepted":
            # Business Rule 2: Verify property is available & check conflicting accepted requests
            if prop.availability_status != "available":
                return ServiceResult(
                    False,
                    "Cannot accept: this property is no longer marked as available.",
                )
            existing_for_prop = self.db.list_rental_requests(property_id=prop.id)
            if any(r["status"] == "accepted" and int(r["id"]) != request_id for r in existing_for_prop):
                return ServiceResult(
                    False,
                    "Conflict detected: another rental request for this property is already accepted.",
                )
            self.db.update_rental_request_status(request_id, "accepted")
            # Mark single-unit properties as occupied (or keep shared if beds remain, but mark occupied if 1 bed)
            if prop.property_type not in ("Shared Accommodation", "Individual Bed"):
                self.db.update_property(prop.id, {"availability_status": "occupied"})
            else:
                sd = prop.shared_details or {"availableBeds": prop.beds}
                rem = max(0, int(sd.get("availableBeds", 1)) - 1)
                sd["availableBeds"] = rem
                updates: Dict[str, Any] = {"shared_details": sd}
                if rem == 0:
                    updates["availability_status"] = "occupied"
                self.db.update_property(prop.id, updates)

            self.db.add_notification(
                int(req["tenant_id"]),
                "Rental Request Accepted!",
                "تم قبول طلب الإيجار!",
                f"Your request for '{prop.title}' was accepted by {host.full_name}.",
                f"وافق {host.full_name} على طلبك لعقار '{prop.title_ar or prop.title}'.",
            )
            return ServiceResult(True, "Request accepted and tenant notified.")

        self.db.update_rental_request_status(request_id, "rejected")
        self.db.add_notification(
            int(req["tenant_id"]),
            "Rental Request Update",
            "تحديث بشأن طلب الإيجار",
            f"Your request for '{prop.title}' was declined.",
            f"تم رفض طلبك لعقار '{prop.title_ar or prop.title}'.",
        )
        return ServiceResult(True, "Request rejected.")

    def list_requests_for_tenant(self, tenant_id: int) -> List[RentalRequest]:
        return [RentalRequest.from_dict(r) for r in self.db.list_rental_requests(tenant_id=tenant_id)]

    def list_requests_for_host(self, host_id: int) -> List[RentalRequest]:
        return [RentalRequest.from_dict(r) for r in self.db.list_rental_requests(host_id=host_id)]

    def contact_host(self, sender: User, property_id: int, message: str) -> ServiceResult:
        if not message.strip():
            return ServiceResult(False, "Please enter a message before sending.")
        prop = self.get_property(property_id)
        if not prop:
            return ServiceResult(False, "Property not found.")
        self.db.create_host_message(prop.id, sender.id, prop.host_id, message.strip())
        self.db.add_notification(
            prop.host_id,
            "New Inquiry Message",
            "رسالة استفسار جديدة",
            f"{sender.full_name} sent a message about '{prop.title}'.",
            f"أرسل {sender.full_name} رسالة حول '{prop.title_ar or prop.title}'.",
        )
        return ServiceResult(True, f"Message sent to {prop.host_name}.")

    # ---------- Admin Governance ----------
    def admin_list_users(self, actor: User, role: str = "all", search: str = "") -> List[User]:
        if actor.role != "admin":
            return []
        return [User.from_dict(r) for r in self.db.list_users(role=role, search=search)]

    def admin_toggle_user_status(self, actor: User, target_user_id: int) -> ServiceResult:
        if actor.role != "admin":
            return ServiceResult(False, "Admin privileges required.")
        if actor.id == target_user_id:
            return ServiceResult(False, "You cannot deactivate your own active Admin account.")
        target = self.get_user(target_user_id)
        if not target:
            return ServiceResult(False, "User not found.")
        next_status = "inactive" if target.status == "active" else "active"
        self.db.update_user(target_user_id, {"status": next_status})
        return ServiceResult(True, f"User {target.full_name} is now {next_status}.", next_status)

    def admin_verify_property(
        self,
        actor: User,
        property_id: int,
        status: str,
        reason: str = "",
    ) -> ServiceResult:
        # Business Rule 3: Only Admin can verify properties
        if actor.role != "admin":
            return ServiceResult(False, "Only Administrators can verify or reject property listings.")
        if status not in ("verified", "rejected"):
            return ServiceResult(False, "Invalid verification status.")
        prop = self.get_property(property_id)
        if not prop:
            return ServiceResult(False, "Property not found.")
        if status == "rejected" and not reason.strip():
            return ServiceResult(False, "Please provide a clear rejection reason for the host.")

        updates: Dict[str, Any] = {
            "verification_status": status,
            "rejection_reason": reason.strip() if status == "rejected" else "",
        }
        self.db.update_property(property_id, updates)
        self.db.add_notification(
            prop.host_id,
            f"Property Verification: {status.title()}",
            f"حالة توثيق العقار: {'موثق' if status == 'verified' else 'مرفوض'}",
            f"'{prop.title}' was marked {status}." + (f" Reason: {reason}" if reason else ""),
            f"تم تحديث حالة '{prop.title_ar or prop.title}' إلى {'موثق' if status == 'verified' else 'مرفوض'}.",
        )
        return ServiceResult(True, f"Property verification updated to {status}.")

    def admin_toggle_publication(self, actor: User, property_id: int) -> ServiceResult:
        if actor.role != "admin":
            return ServiceResult(False, "Admin privileges required.")
        prop = self.get_property(property_id)
        if not prop:
            return ServiceResult(False, "Property not found.")
        next_pub = "unpublished" if prop.publication_status == "published" else "published"
        self.db.update_property(property_id, {"publication_status": next_pub})
        return ServiceResult(True, f"Publication status set to {next_pub}.", next_pub)

    def get_admin_stats(self) -> Dict[str, Any]:
        users = [User.from_dict(u) for u in self.db.list_users()]
        props = self.list_all_properties()
        requests = [RentalRequest.from_dict(r) for r in self.db.list_rental_requests()]

        by_city: Dict[str, int] = {c: 0 for c in CITIES}
        for p in props:
            by_city[p.city] = by_city.get(p.city, 0) + 1

        return {
            "total_users": len(users),
            "total_tenants": sum(1 for u in users if u.role == "tenant"),
            "total_hosts": sum(1 for u in users if u.role == "host"),
            "total_properties": len(props),
            "pending_verifications": sum(1 for p in props if p.verification_status == "pending"),
            "verified_properties": sum(1 for p in props if p.verification_status == "verified"),
            "rejected_properties": sum(1 for p in props if p.verification_status == "rejected"),
            "active_listings": sum(1 for p in props if p.publication_status == "published" and p.availability_status == "available"),
            "total_requests": len(requests),
            "pending_requests": sum(1 for r in requests if r.status == "pending"),
            "accepted_requests": sum(1 for r in requests if r.status == "accepted"),
            "by_city": by_city,
            "recent_requests": requests[:5],
        }

    # ---------- Notifications & Reset ----------
    def get_notifications(self, user_id: int) -> List[Dict[str, Any]]:
        return self.db.list_notifications(user_id)

    def mark_notifications_read(self, user_id: int) -> None:
        self.db.mark_notifications_read(user_id)

    def reset_demo_data(self) -> None:
        self.db.reset_to_demo()
