"""
gui.py — Native Python Tkinter Desktop Interface for MASKAN (Feel At Home).

Implements the modern youthful multi-role application shell and all 17 screens
across Tenant, Host, and Admin workflows, with full English LTR and Arabic RTL
support, connected exclusively to logic.py.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import textwrap
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox, ttk
from typing import Any, Callable, Dict, List, Optional, Tuple

try:
    from PIL import Image, ImageDraw, ImageOps, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

from logic import (
    CITIES,
    DISTANCE_PREFERENCES,
    FACILITIES_LIST,
    NEIGHBORHOODS_BY_CITY,
    PROPERTY_TYPES,
    STAY_DURATIONS,
    AiAssistantService,
    MaskanService,
    MatchBreakdown,
    MatchScorer,
    Property,
    RentalRequest,
    User,
    localize_city,
    localize_type,
    t,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PREFS_FILE = os.path.join(BASE_DIR, ".maskan_desktop_prefs.json")


THEMES: Dict[str, Dict[str, str]] = {
    "light": {
        "bg": "#F5EBDD",
        "surface": "#FFFFFF",
        "surface_muted": "#FAF4EC",
        "sidebar": "#EFE2D1",
        "border": "#E3D2BE",
        "text": "#49372C",
        "text_sec": "#8A786B",
        "primary": "#C8753D",
        "primary_hover": "#B36430",
        "primary_fg": "#FFFFFF",
        "accent": "#E9A66F",
        "success": "#4F8A65",
        "success_bg": "#E9F3EC",
        "warning": "#D69A39",
        "warning_bg": "#FBF3E2",
        "danger": "#C65D50",
        "danger_bg": "#FAECEB",
        "neutral_bg": "#EFE6DA",
    },
    "dark": {
        "bg": "#1B1410",
        "surface": "#261D18",
        "surface_muted": "#30241E",
        "sidebar": "#211813",
        "border": "#42332A",
        "text": "#F5EBDD",
        "text_sec": "#BCA99B",
        "primary": "#D48149",
        "primary_hover": "#E2925C",
        "primary_fg": "#FFFFFF",
        "accent": "#E9A66F",
        "success": "#64A87E",
        "success_bg": "#1D3326",
        "warning": "#E5AB4D",
        "warning_bg": "#372A16",
        "danger": "#DE7568",
        "danger_bg": "#3A201D",
        "neutral_bg": "#332720",
    },
}


# ----------------------------------------------------------------------
# Complete UI Translation Supplement (keeps logic.py untouched)
# ----------------------------------------------------------------------
EXTRA_UI_TR: Dict[str, Tuple[str, str]] = {
    "login_hero_desc": (
        "Discover verified rooms, studios, shared flats, and host families across Benha, Cairo, Giza, and Alexandria with transparent EGP pricing.",
        "اكتشف غرفاً وستوديوهات وشققاً مشتركة وإقامة عائلية موثقة في بنها والقاهرة والجيزة والإسكندرية بأسعار شفافة بالجنيه المصري.",
    ),
    "no_account": ("Don't have an account?", "ليس لديك حساب؟"),
    "show": ("Show", "إظهار"),
    "hide": ("Hide", "إخفاء"),
    "switch_lang_btn": ("العربية (AR)", "English (EN)"),
    "reg_subtitle": (
        "Register as a Tenant or Host (Admin accounts cannot be self-registered).",
        "سجّل كمستأجر أو مُضيف (لا يمكن إنشاء حساب مسؤول من التسجيل العام).",
    ),
    "account_role": ("Account Role *", "نوع الحساب *"),
    "tenant_subtype": ("Tenant Subtype *", "تصنيف المستأجر *"),
    "university": ("University", "الجامعة"),
    "major": ("Faculty / Major (optional)", "الكلية أو التخصص (اختياري)"),
    "workplace": ("Workplace / Preferred Work District", "جهة أو منطقة العمل"),
    "nationality": ("Nationality", "الجنسية"),
    "pref_lang": ("Preferred Language (en / ar)", "اللغة المفضلة (en / ar)"),
    "onboard_title": ("Personalize Your Home Search", "خصّص تفضيلات السكن الخاصة بك"),
    "pref_city": ("Preferred City", "المدينة المفضلة"),
    "pref_neigh": ("Preferred Neighborhood", "الحي المفضل"),
    "min_budget": ("Minimum Monthly Budget (EGP)", "الحد الأدنى للميزانية (ج.م)"),
    "max_budget": ("Maximum Monthly Budget (EGP)", "الحد الأقصى للميزانية (ج.م)"),
    "min_bed": ("Minimum Bedrooms", "الحد الأدنى لغرف النوم"),
    "min_bath": ("Minimum Bathrooms", "الحد الأدنى للحمامات"),
    "stay_dur": ("Intended Stay Duration", "مدة الإقامة المتوقعة"),
    "furn_pref": ("Furnishing Preference", "تفضيل الأثاث"),
    "pref_types": ("Preferred Accommodation Types", "أنواع السكن المفضلة"),
    "pref_facilities": ("Preferred Facilities", "المرافق المطلوبة"),
    "skip_now": ("Skip for Now", "تخطي الآن"),
    "save_explore": ("Save Preferences & Explore", "حفظ التفضيلات والبدء"),
    "quick_filters": ("Quick Filters:", "فلاتر سريعة:"),
    "best_matches": ("Best Matches For You", "أفضل العقارات المطابقة لك"),
    "recently_added": ("Recently Added Properties", "المضاف حديثاً"),
    "popular_locs": ("Popular Locations in Egypt", "مناطق شائعة في مصر"),
    "view_all": ("View All", "عرض الكل"),
    "explore": ("Explore", "استكشف"),
    "active_listings_lbl": ("active listings", "إعلان نشط"),
    "filters": ("Filters", "تصفية النتائج"),
    "keyword_loc": ("Keyword / Location", "كلمة البحث / الموقع"),
    "city": ("City", "المدينة"),
    "neighborhood": ("Neighborhood", "الحي"),
    "rent_range": ("Min / Max Rent (EGP)", "الإيجار (من / إلى)"),
    "prop_type": ("Property Type", "نوع السكن"),
    "min_bb": ("Min Bedrooms / Bathrooms", "أقل غرف / حمامات"),
    "furnishing": ("Furnishing", "الأثاث"),
    "dist_pref": ("Distance Preference", "تفضيل المسافة"),
    "verified_only": ("Verified Only", "الموثق فقط"),
    "available_only": ("Available Only", "المتاح فقط"),
    "facilities": ("Facilities", "المرافق"),
    "apply": ("Apply", "تطبيق"),
    "props_found": ("properties found", "عقار مطابق"),
    "list_view": ("List View", "عرض قائمة"),
    "grid_view": ("Grid View", "عرض شبكة"),
    "no_props_match": ("No properties matched your active filters.", "لا توجد عقارات تطابق الفلاتر المختارة."),
    "try_clear": ("Try clearing filters or broadening your budget range.", "جرّب مسح الفلاتر أو توسيع نطاق الميزانية."),
    "back": ("Back", "رجوع"),
    "prop_details": ("Property Details", "تفاصيل العقار"),
    "match_score_lbl": ("Match Score", "نسبة التوافق"),
    "verification_lbl": ("Verification", "التوثيق"),
    "availability_lbl": ("Availability", "الإتاحة"),
    "host_info": ("Host Information", "بيانات المضيف"),
    "contact_host": ("Contact Host", "تواصل مع المضيف"),
    "request_rental": ("Request Rental", "تقديم طلب إيجار"),
    "move_in_date": ("Desired Move-In Date (YYYY-MM-DD)", "تاريخ الانتقال المطلوب (YYYY-MM-DD)"),
    "expected_dur": ("Expected Stay Duration", "مدة الإقامة المتوقعة"),
    "msg_host": ("Message to Host (optional)", "رسالة للمضيف (اختياري)"),
    "submit_req": ("Submit Rental Request", "إرسال طلب الإيجار"),
    "unavail_banner": (
        "This property is currently occupied/unavailable and cannot accept new rental requests.",
        "هذا العقار محجوز أو غير متاح حالياً ولا يقبل طلبات إيجار جديدة.",
    ),
    "compare_empty": (
        "Select 2 to 4 properties to compare side by side.",
        "اختر من عقارين إلى ٤ عقارات للمقارنة جنباً إلى جنب.",
    ),
    "feature": ("Feature", "المواصفة"),
    "remove": ("Remove", "إزالة"),
    "filter_saved": ("Filter saved:", "تصفية المحفوظات:"),
    "no_favs": ("No saved properties yet.", "لا توجد عقارات محفوظة بعد."),
    "cancel_req": ("Cancel Request", "إلغاء الطلب"),
    "view_prop": ("View Property", "عرض العقار"),
    "personal_info": ("Personal Information", "المعلومات الشخصية"),
    "save_profile": ("Save Profile Changes", "حفظ تعديلات الملف"),
    "saved_prefs": ("Saved Accommodation Preferences", "تفضيلات السكن المحفوظة"),
    "edit_prefs": ("Edit Accommodation Preferences", "تعديل تفضيلات السكن"),
    "appearance_pw": ("Appearance & Password Settings", "المظهر وإعدادات كلمة المرور"),
    "update_pw": ("Update Password", "تحديث كلمة المرور"),
    "total_props": ("Total Properties", "إجمالي العقارات"),
    "active_listings": ("Active Listings", "الإعلانات النشطة"),
    "pending_reqs": ("Pending Requests", "الطلبات المعلقة"),
    "accepted_reqs": ("Accepted Requests", "الطلبات المقبولة"),
    "recent_reqs": ("Recent Rental Requests", "أحدث طلبات الإيجار"),
    "manage_all_reqs": ("Manage All Requests", "إدارة كل الطلبات"),
    "my_props_overview": ("My Properties Overview", "ملخص عقاراتي"),
    "add_prop_title": ("Add New Accommodation Listing", "إضافة إعلان سكن جديد"),
    "edit_prop_title": ("Edit Property Listing", "تعديل بيانات العقار"),
    "publish_listing": ("Publish Listing", "نشر الإعلان"),
    "save_draft": ("Save Draft", "حفظ كمسودة"),
    "cancel": ("Cancel", "إلغاء"),
    "edit": ("Edit", "تعديل"),
    "delete": ("Delete", "حذف"),
    "view": ("View", "عرض"),
    "mark_unavail": ("Mark Unavailable", "تعيين غير متاح"),
    "mark_avail": ("Mark Available", "تعيين متاح"),
    "accept_req": ("Accept Request", "قبول الطلب"),
    "reject": ("Reject", "رفض"),
    "req_details": ("Tenant & Request Info", "تفاصيل المستأجر والطلب"),
    "total_users": ("Total Users", "إجمالي المستخدمين"),
    "tenants": ("Tenants", "المستأجرون"),
    "hosts": ("Hosts", "المضيفون"),
    "pending_ver": ("Pending Verifications", "بانتظار التوثيق"),
    "props_by_city": ("Properties by Egyptian City", "العقارات حسب المدينة"),
    "ver_overview": ("Verification & Request Overview", "نظرة عامة على التوثيق والطلبات"),
    "recent_activity": ("Recent Platform Activity", "أحدث نشاط على المنصة"),
    "filter_btn": ("Filter", "تصفية"),
    "details_btn": ("Details", "تفاصيل"),
    "activate": ("Activate", "تفعيل"),
    "deactivate": ("Deactivate", "إيقاف"),
    "inspect_details": ("Inspect Details", "فحص التفاصيل"),
    "approve_ver": ("Approve Verification", "اعتماد التوثيق"),
    "reject_ver": ("Reject Verification", "رفض التوثيق"),
    "activate_pub": ("Activate Listing", "نشر الإعلان"),
    "deactivate_pub": ("Deactivate Listing", "إلغاء النشر"),
    "all": ("All", "الكل"),
}


# ----------------------------------------------------------------------
# Pure-Python Arabic Contextual Shaper + BiDi Line Reorderer (for Linux X11 Tk)
# ----------------------------------------------------------------------
_ARABIC_FORMS: Dict[str, Tuple[str, str, str, str]] = {
    "\u0621": ("\ufe80", "", "", ""),
    "\u0622": ("\ufe81", "\ufe82", "", ""),
    "\u0623": ("\ufe83", "\ufe84", "", ""),
    "\u0624": ("\ufe85", "\ufe86", "", ""),
    "\u0625": ("\ufe87", "\ufe88", "", ""),
    "\u0626": ("\ufe89", "\ufe8a", "\ufe8b", "\ufe8c"),
    "\u0627": ("\ufe8d", "\ufe8e", "", ""),
    "\u0628": ("\ufe8f", "\ufe90", "\ufe91", "\ufe92"),
    "\u0629": ("\ufe93", "\ufe94", "", ""),
    "\u062a": ("\ufe95", "\ufe96", "\ufe97", "\ufe98"),
    "\u062b": ("\ufe99", "\ufe9a", "\ufe9b", "\ufe9c"),
    "\u062c": ("\ufe9d", "\ufe9e", "\ufe9f", "\ufea0"),
    "\u062d": ("\ufea1", "\ufea2", "\ufea3", "\ufea4"),
    "\u062e": ("\ufea5", "\ufea6", "\ufea7", "\ufea8"),
    "\u062f": ("\ufea9", "\ufeaa", "", ""),
    "\u0630": ("\ufeab", "\ufeac", "", ""),
    "\u0631": ("\ufead", "\ufeae", "", ""),
    "\u0632": ("\ufeaf", "\ufeb0", "", ""),
    "\u0633": ("\ufeb1", "\ufeb2", "\ufeb3", "\ufeb4"),
    "\u0634": ("\ufeb5", "\ufeb6", "\ufeb7", "\ufeb8"),
    "\u0635": ("\ufeb9", "\ufeba", "\ufebb", "\ufebc"),
    "\u0636": ("\ufebd", "\ufebe", "\ufebf", "\ufec0"),
    "\u0637": ("\ufec1", "\ufec2", "\ufec3", "\ufec4"),
    "\u0638": ("\ufec5", "\ufec6", "\ufec7", "\ufec8"),
    "\u0639": ("\ufec9", "\ufeca", "\ufecb", "\ufecc"),
    "\u063a": ("\ufecd", "\ufece", "\ufecf", "\ufed0"),
    "\u0640": ("\u0640", "\u0640", "\u0640", "\u0640"),
    "\u0641": ("\ufed1", "\ufed2", "\ufed3", "\ufed4"),
    "\u0642": ("\ufed5", "\ufed6", "\ufed7", "\ufed8"),
    "\u0643": ("\ufed9", "\ufeda", "\ufedb", "\ufedc"),
    "\u0644": ("\ufedd", "\ufede", "\ufedf", "\ufee0"),
    "\u0645": ("\ufee1", "\ufee2", "\ufee3", "\ufee4"),
    "\u0646": ("\ufee5", "\ufee6", "\ufee7", "\ufee8"),
    "\u0647": ("\ufee9", "\ufeea", "\ufeeb", "\ufeec"),
    "\u0648": ("\ufeed", "\ufeee", "", ""),
    "\u0649": ("\ufeef", "\ufef0", "", ""),
    "\u064a": ("\ufef1", "\ufef2", "\ufef3", "\ufef4"),
}
_LAM_ALEF: Dict[str, Tuple[str, str]] = {
    "\u0622": ("\ufef5", "\ufef6"),
    "\u0623": ("\ufef7", "\ufef8"),
    "\u0625": ("\ufef9", "\ufefa"),
    "\u0627": ("\ufefb", "\ufefc"),
}
_ARABIC_DIACRITICS = set("\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0670")
_ARABIC_RE = re.compile(r"[\u0600-\u06FF]")


def _has_arabic(text: str) -> bool:
    return bool(_ARABIC_RE.search(text))


def _shape_arabic_line(line: str) -> str:
    """Shapes Arabic letters contextually and reorders mixed RTL/LTR runs for X11 Tk."""
    if not _has_arabic(line):
        return line

    # Remove tashkeel marks cleanly so X11 Tk doesn't offset glyphs
    clean = "".join(ch for ch in line if ch not in _ARABIC_DIACRITICS)

    # 1. Contextual joining (including Lam-Alef ligatures)
    shaped_chars: List[str] = []
    n = len(clean)
    i = 0
    while i < n:
        ch = clean[i]
        if ch not in _ARABIC_FORMS:
            shaped_chars.append(ch)
            i += 1
            continue

        prev_connects = False
        if i > 0 and clean[i - 1] in _ARABIC_FORMS:
            prev_forms = _ARABIC_FORMS[clean[i - 1]]
            prev_connects = bool(prev_forms[2])

        # Lam-Alef ligature check
        if ch == "\u0644" and i + 1 < n and clean[i + 1] in _LAM_ALEF:
            lig_iso, lig_fin = _LAM_ALEF[clean[i + 1]]
            shaped_chars.append(lig_fin if prev_connects else lig_iso)
            i += 2
            continue

        next_ch = clean[i + 1] if i + 1 < n else ""
        next_is_ar = next_ch in _ARABIC_FORMS
        forms = _ARABIC_FORMS[ch]  # (iso, fin, ini, med)
        can_connect_next = bool(forms[2]) and next_is_ar

        if prev_connects and can_connect_next and forms[3]:
            shaped_chars.append(forms[3])
        elif prev_connects and forms[1]:
            shaped_chars.append(forms[1])
        elif can_connect_next and forms[2]:
            shaped_chars.append(forms[2])
        else:
            shaped_chars.append(forms[0])
        i += 1

    shaped = "".join(shaped_chars)

    # 2. BiDi visual reordering: keep LTR runs (ASCII/numbers) intact, reverse RTL segments
    mirror = {"(": ")", ")": "(", "[": "]", "]": "["}
    segments: List[Tuple[str, str]] = []  # ('rtl'|'ltr', text)
    ltr_pattern = re.compile(r"[A-Za-z0-9][A-Za-z0-9@._/:,+\-%!]*(?:[ \u00b7\-]+[A-Za-z0-9][A-Za-z0-9@._/:,+\-%!]*)*")
    pos = 0
    for m in ltr_pattern.finditer(shaped):
        if m.start() > pos:
            segments.append(("rtl", shaped[pos : m.start()]))
        segments.append(("ltr", m.group(0)))
        pos = m.end()
    if pos < len(shaped):
        segments.append(("rtl", shaped[pos:]))

    out_parts: List[str] = []
    for kind, seg in reversed(segments):
        if kind == "ltr":
            out_parts.append(seg)
        else:
            rev = "".join(mirror.get(c, c) for c in reversed(seg))
            out_parts.append(rev)
    return "".join(out_parts)


def format_tk_text(text: str, wrap_chars: int = 0) -> str:
    """Formats text safely for Tk across platforms, shaping Arabic RTL on X11 Linux."""
    if not text or not sys.platform.startswith("linux") or not _has_arabic(text):
        return text

    paragraphs = text.split("\n")
    final_lines: List[str] = []
    for para in paragraphs:
        if not para.strip():
            final_lines.append("")
            continue
        if wrap_chars > 0 and len(para) > wrap_chars:
            wrapped = textwrap.wrap(para, width=wrap_chars, break_long_words=False)
            for wl in wrapped:
                final_lines.append(_shape_arabic_line(wl))
        else:
            final_lines.append(_shape_arabic_line(para))
    return "\n".join(final_lines)


# ----------------------------------------------------------------------
# Scrollable Container
# ----------------------------------------------------------------------
class ScrollableFrame(tk.Frame):
    """Vertically scrollable container with mouse-wheel support."""

    def __init__(self, parent: tk.Widget, bg: str, **kwargs: Any) -> None:
        super().__init__(parent, bg=bg, **kwargs)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)

        self.inner_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self._scroll_job: Optional[str] = None
        self.inner.bind("<Configure>", self._on_inner_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _on_inner_configure(self, _event: tk.Event) -> None:
        if self._scroll_job is None:
            self._scroll_job = self.after_idle(self._update_scrollregion)

    def _update_scrollregion(self) -> None:
        self._scroll_job = None
        if self.canvas.winfo_exists():
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.canvas.itemconfigure(self.inner_id, width=event.width)

    def _bind_mousewheel(self, _event: tk.Event) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel_linux)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel_linux)

    def _unbind_mousewheel(self, _event: tk.Event) -> None:
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _on_mousewheel(self, event: tk.Event) -> None:
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_mousewheel_linux(self, event: tk.Event) -> None:
        if event.num == 4:
            self.canvas.yview_scroll(-3, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(3, "units")


# ----------------------------------------------------------------------
# Main Application Class
# ----------------------------------------------------------------------
class MaskanApp(tk.Tk):
    """Modern Native Tkinter Application for MASKAN — Feel At Home."""

    def __init__(self, service: Optional[MaskanService] = None) -> None:
        super().__init__()
        self.service = service or MaskanService()

        # State
        self.theme_name: str = "light"
        self.lang: str = "en"
        self.current_user: Optional[User] = None
        self.current_view: str = "login"
        self.selected_property_id: Optional[int] = None
        self.editing_property_id: Optional[int] = None
        self.compare_ids: List[int] = []
        self.view_mode: str = "grid"
        self.remember_email: str = ""
        self._toast_after_id: Optional[str] = None
        self._image_cache: Dict[Tuple[Any, ...], Any] = {}
        self._shape_cache: Dict[Tuple[Any, ...], Any] = {}
        self._corner_cache: Dict[Tuple[Any, ...], Tuple[Any, Any, Any, Any, int]] = {}
        self._shell_signature: Optional[Tuple[Any, ...]] = None
        self._shell_refs: Dict[str, Any] = {}
        self._preserve_scroll_once: bool = False
        self._home_cursor: str = self._init_home_cursor()

        self.filter_vars: Dict[str, Any] = {
            "search": "",
            "city": "All",
            "neighborhood": "All",
            "min_rent": "",
            "max_rent": "",
            "property_type": "All",
            "bedrooms": "0",
            "bathrooms": "0",
            "furnishing": "All",
            "verified_only": False,
            "available_only": False,
            "facilities": [],
            "distance_preference": "Any",
            "stay_duration": "Any",
            "sort_by": "best_match",
        }
        self.ai_search_state: Dict[str, Any] = {"query": "", "result": None}

        self._load_desktop_prefs()

        self.title("MASKAN — Feel At Home")
        self.geometry("1352x808+0+0")
        self.minsize(980, 660)
        try:
            self.configure(cursor=self._home_cursor)
        except tk.TclError:
            pass
        try:
            self.attributes("-zoomed", True)
        except tk.TclError:
            pass

        self._setup_styles()
        self.root_container = tk.Frame(self, bg=self.palette["bg"])
        self.root_container.pack(fill="both", expand=True)

        self.toast_label: Optional[tk.Label] = None
        self.render()
        self.after(60, self._warm_photo_cache)

    def _init_home_cursor(self) -> str:
        """Creates a crisp X11 Home-sign cursor bitmap + outline mask and returns its Tk cursor string."""
        rows = [
            ".........##.........",
            "........####........",
            ".......######.......",
            "......########..##..",
            ".....#############..",
            "....##############..",
            "...################.",
            "..##################",
            "####################",
            "..################..",
            "..################..",
            "..#####......#####..",
            "..#####......#####..",
            "..#####......#####..",
            "..#####......#####..",
            "..#####......#####..",
            "..################..",
            "....................",
            "....................",
            "....................",
        ]
        h = len(rows)
        w = len(rows[0])
        mask_grid = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                if rows[y][x] == "#":
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = y + dy, x + dx
                            if 0 <= ny < h and 0 <= nx < w:
                                mask_grid[ny][nx] = True

        def to_xbm(name: str, pred: Callable[[int, int], bool]) -> str:
            bpl = (w + 7) // 8
            data: List[str] = []
            for y in range(h):
                for bx in range(bpl):
                    val = 0
                    for bit in range(8):
                        x = bx * 8 + bit
                        if x < w and pred(x, y):
                            val |= 1 << bit
                    data.append(f"0x{val:02x}")
            return (
                f"#define {name}_width {w}\n"
                f"#define {name}_height {h}\n"
                f"#define {name}_x_hot 9\n"
                f"#define {name}_y_hot 0\n"
                f"static unsigned char {name}_bits[] = {{ {', '.join(data)} }};\n"
            )

        try:
            tmp_dir = tempfile.gettempdir()
            fg_path = os.path.join(tmp_dir, "maskan_home_fg.xbm")
            mk_path = os.path.join(tmp_dir, "maskan_home_mask.xbm")
            with open(fg_path, "w", encoding="ascii") as fh:
                fh.write(to_xbm("home", lambda x, y: rows[y][x] == "#"))
            with open(mk_path, "w", encoding="ascii") as fh:
                fh.write(to_xbm("home_mask", lambda x, y: mask_grid[y][x]))
            return f"@{fg_path} {mk_path} #C8753D #FFFFFF"
        except Exception:
            return "hand2"

    def _warm_photo_cache(self) -> None:
        """Pre-decodes the 6 property card thumbnails in the background for instant navigation."""
        if not HAS_PIL:
            return
        try:
            for pr in self.service.list_all_properties():
                p_path = pr.primary_image_path()
                if p_path:
                    self.load_photo(p_path, 300, 172, radius=12)
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Direction & Bilingual Helpers
    # ------------------------------------------------------------------
    @property
    def is_rtl(self) -> bool:
        return self.lang == "ar"

    @property
    def s_start(self) -> str:
        return "right" if self.is_rtl else "left"

    @property
    def s_end(self) -> str:
        return "left" if self.is_rtl else "right"

    @property
    def a_start(self) -> str:
        return "e" if self.is_rtl else "w"

    @property
    def a_end(self) -> str:
        return "w" if self.is_rtl else "e"

    @property
    def j_start(self) -> str:
        return "right" if self.is_rtl else "left"

    @property
    def palette(self) -> Dict[str, str]:
        return THEMES[self.theme_name]

    def tr(self, key: str) -> str:
        if key in EXTRA_UI_TR:
            return EXTRA_UI_TR[key][1 if self.lang == "ar" else 0]
        return t(self.lang, key)

    def txt(self, value: str, wrap_chars: int = 0) -> str:
        return format_tk_text(value, wrap_chars=wrap_chars)

    def _font(self, size: int = 10, weight: str = "normal", text: str = "") -> Tuple[str, int, str]:
        if self.lang == "ar" or (text and _has_arabic(text)):
            family = "Noto Sans Arabic" if sys.platform.startswith("linux") else "Segoe UI"
        else:
            family = "Noto Sans" if sys.platform.startswith("linux") else "Segoe UI"
        return (family, size, weight)

    def _load_desktop_prefs(self) -> None:
        if os.path.exists(PREFS_FILE):
            try:
                with open(PREFS_FILE, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                    if data.get("theme") in ("light", "dark"):
                        self.theme_name = data["theme"]
                    if data.get("lang") in ("en", "ar"):
                        self.lang = data["lang"]
                    self.remember_email = data.get("remember_email", "")
            except Exception:
                pass

    def _save_desktop_prefs(self) -> None:
        try:
            with open(PREFS_FILE, "w", encoding="utf-8") as fh:
                json.dump(
                    {
                        "theme": self.theme_name,
                        "lang": self.lang,
                        "remember_email": self.remember_email,
                    },
                    fh,
                )
        except Exception:
            pass

    def _setup_styles(self) -> None:
        p = self.palette
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background=p["bg"])
        style.configure(
            "TCombobox",
            fieldbackground=p["surface"],
            background=p["surface_muted"],
            foreground=p["text"],
            bordercolor=p["border"],
            arrowcolor=p["text"],
            padding=5,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", p["surface"])],
            foreground=[("readonly", p["text"])],
        )
        style.configure(
            "TScrollbar",
            background=p["surface_muted"],
            troughcolor=p["bg"],
            bordercolor=p["border"],
            arrowcolor=p["text_sec"],
        )

    def toggle_theme(self) -> None:
        self.theme_name = "dark" if self.theme_name == "light" else "light"
        self._save_desktop_prefs()
        self._setup_styles()
        self._shape_cache.clear()
        self._corner_cache.clear()
        self._image_cache.clear()
        self._shell_signature = None
        self.render()

    def toggle_language(self) -> None:
        self.lang = "ar" if self.lang == "en" else "en"
        self._save_desktop_prefs()
        self._shell_signature = None
        self.render()

    def navigate(self, view: str, property_id: Optional[int] = None, edit_id: Optional[int] = None) -> None:
        if property_id is not None:
            self.selected_property_id = property_id
        self.editing_property_id = edit_id
        self.current_view = view
        self.render()

    def show_toast(self, message: str, kind: str = "info") -> None:
        p = self.palette
        colors = {
            "success": (p["success_bg"], p["success"]),
            "error": (p["danger_bg"], p["danger"]),
            "info": (p["surface"], p["text"]),
        }
        bg_c, fg_c = colors.get(kind, colors["info"])

        if self.toast_label and self.toast_label.winfo_exists():
            self.toast_label.destroy()
        if self._toast_after_id:
            try:
                self.after_cancel(self._toast_after_id)
            except Exception:
                pass

        disp = self.txt(message)
        self.toast_label = tk.Label(
            self,
            text=f"  {disp}  ",
            bg=bg_c,
            fg=fg_c,
            font=self._font(10, "bold", message),
            padx=18,
            pady=10,
            bd=1,
            relief="solid",
            highlightbackground=fg_c,
        )
        self.toast_label.place(relx=0.5, rely=0.95, anchor="s")
        self._toast_after_id = self.after(3400, self._hide_toast)

    def _hide_toast(self) -> None:
        if self.toast_label and self.toast_label.winfo_exists():
            self.toast_label.destroy()
            self.toast_label = None

    # ------------------------------------------------------------------
    # Modern Rounded UI Primitives (PIL-accelerated + smooth fallback)
    # ------------------------------------------------------------------
    def _rounded_rect_photo(
        self,
        w: int,
        h: int,
        radius: int,
        fill: str,
        outline: str,
        outer_bg: str,
    ) -> Optional[Any]:
        if not HAS_PIL or w < 6 or h < 6:
            return None
        key = (w, h, radius, fill, outline, outer_bg)
        if key in self._shape_cache:
            return self._shape_cache[key]
        if len(self._shape_cache) > 400:
            self._shape_cache.clear()

        if w * h > 36000:
            # Fast 9-slice corner composition: <0.5 ms per card with 2x anti-aliased corners
            r = min(radius, max(2, min(w, h) // 2 - 2))
            ckey = (r, fill, outline, outer_bg)
            if ckey not in self._corner_cache:
                cs = r + 2
                box_sz = cs * 2 + 8
                s = 2
                sample = Image.new("RGB", (box_sz * s, box_sz * s), outer_bg)
                ImageDraw.Draw(sample).rounded_rectangle(
                    [0, 0, box_sz * s - 1, box_sz * s - 1],
                    radius=r * s,
                    fill=fill,
                    outline=outline,
                    width=s,
                )
                sm = sample.resize((box_sz, box_sz), Image.Resampling.BILINEAR)
                tl = sm.crop((0, 0, cs, cs))
                tr = sm.crop((box_sz - cs, 0, box_sz, cs))
                bl = sm.crop((0, box_sz - cs, cs, box_sz))
                br = sm.crop((box_sz - cs, box_sz - cs, box_sz, box_sz))
                self._corner_cache[ckey] = (tl, tr, bl, br, cs)
            tl, tr, bl, br, cs = self._corner_cache[ckey]
            img = Image.new("RGB", (w, h), fill)
            ImageDraw.Draw(img).rectangle([0, 0, w - 1, h - 1], outline=outline)
            img.paste(tl, (0, 0))
            img.paste(tr, (w - cs, 0))
            img.paste(bl, (0, h - cs))
            img.paste(br, (w - cs, h - cs))
            photo = ImageTk.PhotoImage(img)
        else:
            scale = 2
            img = Image.new("RGB", (w * scale, h * scale), outer_bg)
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle(
                [1, 1, w * scale - 2, h * scale - 2],
                radius=min(radius * scale, min(w, h)),
                fill=fill,
                outline=outline,
                width=scale,
            )
            photo = ImageTk.PhotoImage(img.resize((w, h), Image.Resampling.BILINEAR))

        self._shape_cache[key] = photo
        return photo

    def make_card(
        self,
        parent: tk.Widget,
        padx: int = 18,
        pady: int = 18,
        bg: Optional[str] = None,
        outer_bg: Optional[str] = None,
        radius: int = 14,
    ) -> tk.Frame:
        p = self.palette
        card_bg = bg or p["surface"]
        if outer_bg is None:
            try:
                outer_bg = str(parent.cget("bg"))
            except Exception:
                outer_bg = p["bg"]

        frame = tk.Frame(parent, bg=card_bg, padx=padx, pady=pady, bd=0, highlightthickness=0)
        if not HAS_PIL:
            frame.configure(highlightthickness=1, highlightbackground=p["border"])
            return frame

        bg_lbl = tk.Label(frame, bd=0, bg=outer_bg)
        bg_lbl.place(x=-padx, y=-pady, width=10, height=10)
        bg_lbl.lower()
        last_size = [0, 0]

        def on_resize(event: tk.Event) -> None:
            w, h = event.width, event.height
            if w > 12 and h > 12 and (abs(w - last_size[0]) > 1 or abs(h - last_size[1]) > 1):
                last_size[0], last_size[1] = w, h
                im = self._rounded_rect_photo(w, h, radius, card_bg, p["border"], outer_bg)
                if im:
                    bg_lbl.configure(image=im)
                    bg_lbl.image = im
                    bg_lbl.place(x=-padx, y=-pady, width=w, height=h)

        frame.bind("<Configure>", on_resize)
        return frame

    def make_label(
        self,
        parent: tk.Widget,
        text: str,
        size: int = 10,
        weight: str = "normal",
        fg: Optional[str] = None,
        bg: Optional[str] = None,
        wraplength: int = 0,
        anchor: Optional[str] = None,
        justify: Optional[str] = None,
        padx: int = 0,
        pady: int = 0,
    ) -> tk.Label:
        p = self.palette
        if bg is None:
            try:
                bg = str(parent.cget("bg"))
            except Exception:
                bg = p["surface"]
        fg = fg or p["text"]
        wrap_chars = max(24, int(wraplength / max(5.5, size * 0.62))) if wraplength else 0
        display = self.txt(text, wrap_chars=wrap_chars)
        lbl = tk.Label(
            parent,
            text=display,
            bg=bg,
            fg=fg,
            font=self._font(size, weight, text),
            anchor=anchor or self.a_start,
            justify=justify or self.j_start,
            padx=padx,
            pady=pady,
        )
        if wraplength and not (_has_arabic(text) and sys.platform.startswith("linux")):
            lbl.configure(wraplength=wraplength)
        return lbl

    def make_chip(
        self,
        parent: tk.Widget,
        text: str,
        bg_color: str,
        fg_color: str,
        font_size: int = 8,
        radius: int = 10,
    ) -> tk.Label:
        """Compact modern rounded status pill/chip."""
        outer_bg = str(parent.cget("bg"))
        disp = self.txt(text)
        fnt = self._font(font_size, "bold", text)
        if not HAS_PIL:
            return tk.Label(parent, text=disp, bg=bg_color, fg=fg_color, font=fnt, padx=8, pady=3)
        tw = tkfont.Font(font=fnt).measure(disp)
        w = max(48, tw + 18)
        h = 24
        im = self._rounded_rect_photo(w, h, radius, bg_color, bg_color, outer_bg)
        lbl = tk.Label(parent, text=disp, image=im, compound="center", fg=fg_color, bg=outer_bg, font=fnt, bd=0)
        lbl.image = im
        return lbl

    def make_button(
        self,
        parent: tk.Widget,
        text: str,
        command: Callable[[], None],
        variant: str = "secondary",
        padx: int = 14,
        pady: int = 7,
        font_size: int = 10,
        radius: int = 10,
        anchor: str = "center",
    ) -> tk.Widget:
        p = self.palette
        try:
            outer_bg = str(parent.cget("bg"))
        except Exception:
            outer_bg = p["surface"]

        styles = {
            "primary": (p["primary"], p["primary_fg"], p["primary_hover"], p["primary"]),
            "secondary": (p["surface_muted"], p["text"], p["neutral_bg"], p["border"]),
            "ghost": (outer_bg, p["text_sec"], p["surface_muted"], outer_bg),
            "success": (p["success"], "#FFFFFF", p["success"], p["success"]),
            "danger": (p["danger"], "#FFFFFF", p["danger"], p["danger"]),
            "warning": (p["warning"], "#FFFFFF", p["warning"], p["warning"]),
        }
        bg_c, fg_c, hover_c, border_c = styles.get(variant, styles["secondary"])
        disp = self.txt(text)
        weight = "bold" if variant in ("primary", "success", "danger") else "normal"
        fnt = self._font(font_size, weight, text)

        if not HAS_PIL:
            btn = tk.Button(
                parent,
                text=disp,
                command=command,
                bg=bg_c,
                fg=fg_c,
                activebackground=hover_c,
                activeforeground=fg_c,
                font=fnt,
                relief="flat",
                bd=0,
                padx=padx,
                pady=pady,
                cursor=self._home_cursor,
                highlightthickness=1,
                highlightbackground=border_c,
            )
            return btn

        lines = disp.split("\n")
        measurer = tkfont.Font(font=fnt)
        tw = max((measurer.measure(ln) for ln in lines), default=40)
        line_h = measurer.metrics("linespace")
        nat_w = max(58, tw + padx * 2 + 12)
        nat_h = max(30, len(lines) * line_h + pady * 2)

        img_norm = self._rounded_rect_photo(nat_w, nat_h, radius, bg_c, border_c, outer_bg)

        lbl = tk.Label(
            parent,
            text=disp,
            image=img_norm,
            compound="center",
            fg=fg_c,
            bg=outer_bg,
            font=fnt,
            cursor=self._home_cursor,
            bd=0,
            takefocus=1,
        )
        lbl.image = img_norm
        state_imgs: Dict[str, Any] = {"norm": img_norm, "hov": None, "w": nat_w, "h": nat_h}

        def on_cfg(e: tk.Event) -> None:
            if e.width > 12 and e.height > 12 and (abs(e.width - state_imgs["w"]) > 2 or abs(e.height - state_imgs["h"]) > 2):
                state_imgs["w"], state_imgs["h"] = e.width, e.height
                state_imgs["norm"] = self._rounded_rect_photo(e.width, e.height, radius, bg_c, border_c, outer_bg)
                state_imgs["hov"] = None
                lbl.configure(image=state_imgs["norm"])
                lbl.image = state_imgs["norm"]

        def on_enter(_e: tk.Event) -> None:
            if state_imgs["hov"] is None:
                state_imgs["hov"] = self._rounded_rect_photo(state_imgs["w"], state_imgs["h"], radius, hover_c, border_c, outer_bg)
            lbl.configure(image=state_imgs["hov"])
            lbl.image = state_imgs["hov"]

        def on_leave(_e: tk.Event) -> None:
            lbl.configure(image=state_imgs["norm"])
            lbl.image = state_imgs["norm"]

        lbl.bind("<Configure>", on_cfg)
        lbl.bind("<Enter>", on_enter)
        lbl.bind("<Leave>", on_leave)
        lbl.bind("<Button-1>", lambda _e: command())
        lbl.bind("<Return>", lambda _e: command())
        lbl.bind("<space>", lambda _e: command())
        return lbl

    def make_entry(
        self,
        parent: tk.Widget,
        textvariable: Optional[tk.StringVar] = None,
        show: str = "",
        width: int = 28,
    ) -> tk.Entry:
        p = self.palette
        entry = tk.Entry(
            parent,
            textvariable=textvariable,
            show=show,
            width=width,
            bg=p["surface"],
            fg=p["text"],
            insertbackground=p["text"],
            relief="flat",
            bd=0,
            font=self._font(10),
            justify="right" if self.is_rtl else "left",
            highlightthickness=1,
            highlightbackground=p["border"],
            highlightcolor=p["primary"],
        )
        return entry

    def make_avatar(self, parent: tk.Widget, full_name: str, size: int = 38) -> tk.Canvas:
        p = self.palette
        try:
            bg = str(parent.cget("bg"))
        except Exception:
            bg = p["surface"]
        parts = [pt for pt in full_name.strip().split() if pt]
        initials = (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper() if parts else "M"
        cv = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        cv.create_oval(2, 2, size - 2, size - 2, fill=p["primary"], outline="")
        cv.create_text(size // 2, size // 2, text=initials, fill="#FFFFFF", font=self._font(max(9, size // 3), "bold"))
        return cv

    def load_photo(self, rel_path: Optional[str], width: int, height: int, radius: int = 12) -> Optional[Any]:
        if not HAS_PIL or not rel_path:
            return None
        abs_path = rel_path if os.path.isabs(rel_path) else os.path.join(BASE_DIR, rel_path)
        if not os.path.exists(abs_path):
            return None
        key = (abs_path, width, height, radius, self.theme_name)
        if key in self._image_cache:
            return self._image_cache[key]
        try:
            img = Image.open(abs_path)
            try:
                img.draft("RGB", (width * 2, height * 2))
            except Exception:
                pass
            img = img.convert("RGBA")
            img = ImageOps.fit(img, (width, height), method=Image.Resampling.BILINEAR)
            if radius > 0:
                mask = Image.new("L", (width, height), 0)
                ImageDraw.Draw(mask).rounded_rectangle([0, 0, width, height], radius=radius, fill=255)
                bg_rgba = Image.new("RGBA", (width, height), self.palette["surface"])
                bg_rgba.paste(img, (0, 0), mask)
                img = bg_rgba
            photo = ImageTk.PhotoImage(img.convert("RGB"))
            self._image_cache[key] = photo
            return photo
        except Exception:
            return None

    def render_property_visual(
        self,
        parent: tk.Widget,
        prop: Property,
        width: int = 300,
        height: int = 175,
        override_path: Optional[str] = None,
    ) -> tk.Widget:
        p = self.palette
        img_path = override_path or prop.primary_image_path()
        photo = self.load_photo(img_path, width, height, radius=12)
        if photo is not None:
            lbl = tk.Label(parent, image=photo, bg=p["surface"], bd=0)
            lbl.image = photo
            return lbl

        canvas = tk.Canvas(
            parent,
            width=width,
            height=height,
            bg=p["surface_muted"],
            highlightthickness=1,
            highlightbackground=p["border"],
            bd=0,
        )
        for x in range(0, width, 24):
            canvas.create_line(x, 0, x, height, fill=p["border"], width=1)
        for y in range(0, height, 24):
            canvas.create_line(0, y, width, y, fill=p["border"], width=1)

        pad_x, pad_y = 26, 24
        canvas.create_rectangle(pad_x, pad_y, width - pad_x, height - pad_y, outline=p["primary"], width=2, fill=p["surface"])
        mid_x = int(width * 0.56)
        canvas.create_line(mid_x, pad_y, mid_x, height - pad_y, fill=p["accent"], width=1, dash=(4, 3))
        canvas.create_line(pad_x, int(height * 0.52), mid_x, int(height * 0.52), fill=p["accent"], width=1)

        canvas.create_text(pad_x + 12, pad_y + 16, anchor="nw", text=prop.architectural_code, fill=p["primary"], font=self._font(9, "bold"))
        bottom_txt = self.txt(f"{localize_city(prop.city, self.lang)} · {prop.bedrooms}BD · {prop.bathrooms}BA")
        canvas.create_text(pad_x + 12, height - pad_y - 16, anchor="sw", text=bottom_txt, fill=p["text"], font=self._font(9, "bold", bottom_txt))
        type_txt = self.txt(localize_type(prop.property_type, self.lang))
        canvas.create_text(width - pad_x - 12, pad_y + 16, anchor="ne", text=type_txt, fill=p["text_sec"], font=self._font(8, "normal", type_txt))
        return canvas

    def _clear_container(self, container: tk.Widget) -> None:
        for w in container.winfo_children():
            w.destroy()

    # ------------------------------------------------------------------
    # Root Render Router
    # ------------------------------------------------------------------
    def render(self) -> None:
        self.root_container.configure(bg=self.palette["bg"])

        if not self.current_user:
            self._shell_signature = None
            self._shell_refs.clear()
            self._clear_container(self.root_container)
            if self.current_view == "register":
                self._render_register_screen()
            else:
                self._render_login_screen()
            return

        if self.current_view == "tenant_onboarding" and self.current_user.role == "tenant":
            self._shell_signature = None
            self._shell_refs.clear()
            self._clear_container(self.root_container)
            self._render_onboarding_screen()
            return

        self._render_app_shell()

    # ------------------------------------------------------------------
    # SCREEN 1 — LOGIN (Modern Startup Split + True RTL Mirror)
    # ------------------------------------------------------------------
    def _render_login_screen(self) -> None:
        p = self.palette
        wrapper = tk.Frame(self.root_container, bg=p["bg"])
        wrapper.pack(fill="both", expand=True)

        # Top utility strip
        top = tk.Frame(wrapper, bg=p["bg"], padx=32, pady=16)
        top.pack(fill="x")
        self.make_label(top, f"{self.tr('brand_name')}  ·  {self.tr('brand_sub')}", size=13, weight="bold", fg=p["primary"], bg=p["bg"]).pack(side=self.s_start)

        util_box = tk.Frame(top, bg=p["bg"])
        util_box.pack(side=self.s_end)
        self.make_button(util_box, self.tr("switch_lang_btn"), self.toggle_language, variant="secondary", font_size=9, radius=14).pack(side=self.s_start, padx=4)
        self.make_button(
            util_box,
            self.tr("dark") if self.theme_name == "light" else self.tr("light"),
            self.toggle_theme,
            variant="secondary",
            font_size=9,
            radius=14,
        ).pack(side=self.s_start, padx=4)

        center = tk.Frame(wrapper, bg=p["bg"])
        center.pack(expand=True, fill="both", padx=48, pady=10)
        center.grid_columnconfigure(0, weight=5)
        center.grid_columnconfigure(1, weight=5)
        center.grid_rowconfigure(0, weight=1)

        brand_col = 1 if self.is_rtl else 0
        form_col = 0 if self.is_rtl else 1

        # Brand & Demo Showcase Card
        left = self.make_card(center, padx=28, pady=26, bg=p["surface_muted"], outer_bg=p["bg"], radius=18)
        left.grid(row=0, column=brand_col, sticky="nsew", padx=(12 if self.is_rtl else 0, 0 if self.is_rtl else 12), pady=10)

        self.make_label(left, "MASKAN" if not self.is_rtl else "مسكن — MASKAN", size=24, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(anchor=self.a_start)
        self.make_label(left, self.tr("slogan"), size=14, weight="bold", fg=p["text"], bg=p["surface_muted"], wraplength=440).pack(anchor=self.a_start, pady=(6, 8))
        self.make_label(left, self.tr("login_hero_desc"), size=10, fg=p["text_sec"], bg=p["surface_muted"], wraplength=450).pack(anchor=self.a_start, pady=(0, 14))

        photo = self.load_photo("src/assets/images/egypt_zamalek_studio_1796775572903.jpg", 440, 210, radius=14)
        if photo:
            img_lbl = tk.Label(left, image=photo, bg=p["surface_muted"], bd=0)
            img_lbl.image = photo
            img_lbl.pack(anchor=self.a_start, pady=(0, 16))

        self.make_label(left, self.tr("demo_access"), size=11, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(2, 2))
        self.make_label(left, self.tr("demo_notice"), size=9, fg=p["text_sec"], bg=p["surface_muted"], wraplength=440).pack(anchor=self.a_start, pady=(0, 10))

        demo_row = tk.Frame(left, bg=p["surface_muted"])
        demo_row.pack(fill="x")
        for label, email in [
            (self.tr("demo_tenant"), "tenant@maskan.demo"),
            (self.tr("demo_host"), "host@maskan.demo"),
            (self.tr("demo_admin"), "admin@maskan.demo"),
        ]:
            self.make_button(
                demo_row,
                f"{label}\n{email}",
                lambda e=email: self._perform_login(e, "Maskan2026!", remember=True),
                variant="secondary",
                padx=8,
                pady=7,
                font_size=9,
                radius=12,
            ).pack(side=self.s_start, padx=4, fill="x", expand=True)

        # Login Form Card
        right = self.make_card(center, padx=34, pady=32, bg=p["surface"], outer_bg=p["bg"], radius=18)
        right.grid(row=0, column=form_col, sticky="nsew", padx=(0 if self.is_rtl else 12, 12 if self.is_rtl else 0), pady=10)

        self.make_label(right, self.tr("login_btn"), size=18, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(14, 4))
        self.make_label(right, self.tr("closing"), size=10, fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 22))

        email_var = tk.StringVar(value=self.remember_email or "tenant@maskan.demo")
        pw_var = tk.StringVar(value="Maskan2026!" if self.remember_email else "")
        show_pw_var = tk.BooleanVar(value=False)
        remember_var = tk.BooleanVar(value=bool(self.remember_email))
        error_var = tk.StringVar(value="")

        self.make_label(right, self.tr("email"), size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
        email_entry = self.make_entry(right, textvariable=email_var, width=40)
        email_entry.pack(fill="x", ipady=8, pady=(5, 14))

        self.make_label(right, self.tr("password"), size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
        pw_row = tk.Frame(right, bg=p["surface"])
        pw_row.pack(fill="x", pady=(5, 10))
        pw_entry = self.make_entry(pw_row, textvariable=pw_var, show="•", width=32)
        pw_entry.pack(side=self.s_start, fill="x", expand=True, ipady=8)

        def toggle_pw() -> None:
            show_pw_var.set(not show_pw_var.get())
            pw_entry.configure(show="" if show_pw_var.get() else "•")
            new_lbl = self.txt(self.tr("hide") if show_pw_var.get() else self.tr("show"))
            toggle_btn.configure(text=new_lbl)

        toggle_btn = self.make_button(pw_row, self.tr("show"), toggle_pw, variant="secondary", padx=12, pady=6, font_size=9, radius=10)
        toggle_btn.pack(side=self.s_start, padx=6)

        tk.Checkbutton(
            right,
            text=self.txt(self.tr("remember_me")),
            variable=remember_var,
            bg=p["surface"],
            fg=p["text_sec"],
            selectcolor=p["surface"],
            activebackground=p["surface"],
            font=self._font(9, "normal", self.tr("remember_me")),
        ).pack(anchor=self.a_start, pady=(4, 10))

        err_lbl = tk.Label(right, textvariable=error_var, bg=p["surface"], fg=p["danger"], font=self._font(9, "bold"), anchor=self.a_start, justify=self.j_start)
        err_lbl.pack(fill="x", pady=(0, 8))

        def do_login() -> None:
            res = self._perform_login(email_var.get(), pw_var.get(), remember_var.get(), silent_toast=True)
            if not res.ok:
                error_var.set(self.txt(res.message))

        self.make_button(right, self.tr("login_btn"), do_login, variant="primary", pady=11, font_size=11, radius=12).pack(fill="x", pady=(4, 16))

        reg_row = tk.Frame(right, bg=p["surface"])
        reg_row.pack(fill="x", pady=(6, 0))
        self.make_label(reg_row, self.tr("no_account"), size=10, fg=p["text_sec"], bg=p["surface"]).pack(side=self.s_start)
        self.make_button(reg_row, self.tr("create_account"), lambda: self.navigate("register"), variant="ghost", font_size=10).pack(side=self.s_start, padx=6)

        pw_entry.bind("<Return>", lambda _e: do_login())

    def _perform_login(self, email: str, password: str, remember: bool = False, silent_toast: bool = False):
        res = self.service.login(email, password)
        if not res.ok:
            if not silent_toast:
                self.show_toast(res.message, "error")
            return res

        user: User = res.data
        self.current_user = user
        self.remember_email = user.email if remember else ""
        self._save_desktop_prefs()

        if user.role == "tenant":
            prefs = self.service.get_preferences(user.id)
            self.current_view = "tenant_home" if prefs.onboarding_completed else "tenant_onboarding"
        elif user.role == "host":
            self.current_view = "host_dashboard"
        else:
            self.current_view = "admin_dashboard"

        toast_msg = (
            f"مرحباً بعودتك إلى مسكن ({user.full_name})"
            if self.lang == "ar"
            else f"{res.message} ({user.full_name})"
        )
        self.show_toast(toast_msg, "success")
        self.render()
        return res

    # ------------------------------------------------------------------
    # SCREEN 2 — REGISTRATION
    # ------------------------------------------------------------------
    def _render_register_screen(self) -> None:
        p = self.palette
        scroll = ScrollableFrame(self.root_container, bg=p["bg"])
        scroll.pack(fill="both", expand=True)
        outer = scroll.inner

        top = tk.Frame(outer, bg=p["bg"], padx=32, pady=16)
        top.pack(fill="x")
        back_txt = f"{self.tr('back_to_login')} →" if self.is_rtl else f"← {self.tr('back_to_login')}"
        self.make_button(top, back_txt, lambda: self.navigate("login"), variant="secondary").pack(side=self.s_start)
        self.make_button(top, self.tr("switch_lang_btn"), self.toggle_language, variant="secondary", radius=14).pack(side=self.s_end)

        card = self.make_card(outer, padx=32, pady=28, bg=p["surface"], outer_bg=p["bg"], radius=18)
        card.pack(pady=12, padx=130, fill="x")

        self.make_label(card, self.tr("create_account"), size=18, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
        self.make_label(card, self.tr("reg_subtitle"), size=10, fg=p["text_sec"], bg=p["surface"], wraplength=760).pack(anchor=self.a_start, pady=(4, 16))

        name_v = tk.StringVar()
        email_v = tk.StringVar()
        phone_v = tk.StringVar(value="+20 ")
        pw_v = tk.StringVar()
        cpw_v = tk.StringVar()
        role_v = tk.StringVar(value="tenant")
        subtype_v = tk.StringVar(value="student")
        uni_v = tk.StringVar()
        major_v = tk.StringVar()
        work_v = tk.StringVar()
        nat_v = tk.StringVar()
        pref_lang_v = tk.StringVar(value="en")
        err_v = tk.StringVar()

        grid = tk.Frame(card, bg=p["surface"])
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        def add_field(r: int, c: int, label: str, var: tk.StringVar, show: str = "") -> None:
            col = (1 - c) if self.is_rtl else c
            box = tk.Frame(grid, bg=p["surface"])
            box.grid(row=r, column=col, sticky="ew", padx=8, pady=6)
            self.make_label(box, label, size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
            self.make_entry(box, textvariable=var, show=show).pack(fill="x", ipady=6, pady=(3, 0))

        add_field(0, 0, self.tr("full_name") + " *", name_v)
        add_field(0, 1, self.tr("email") + " *", email_v)
        add_field(1, 0, self.tr("phone") + " *", phone_v)
        add_field(1, 1, self.tr("password") + " *", pw_v, show="•")
        add_field(2, 0, self.tr("confirm_password") + " *", cpw_v, show="•")

        role_box = tk.Frame(grid, bg=p["surface"])
        role_box.grid(row=2, column=0 if self.is_rtl else 1, sticky="ew", padx=8, pady=6)
        self.make_label(role_box, self.tr("account_role"), size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
        r_btns = tk.Frame(role_box, bg=p["surface"])
        r_btns.pack(anchor=self.a_start, pady=4)
        for val, lbl in [("tenant", self.tr("tenant")), ("host", self.tr("host"))]:
            tk.Radiobutton(
                r_btns,
                text=self.txt(lbl),
                variable=role_v,
                value=val,
                command=lambda: refresh_conditional(),
                bg=p["surface"],
                fg=p["text"],
                selectcolor=p["surface"],
                font=self._font(10, "normal", lbl),
            ).pack(side=self.s_start, padx=8)

        cond_frame = self.make_card(card, padx=16, pady=14, bg=p["surface_muted"], outer_bg=p["surface"], radius=14)

        def refresh_conditional() -> None:
            for w in cond_frame.winfo_children():
                if w.winfo_manager() != "place":
                    w.destroy()
            if role_v.get() != "tenant":
                cond_frame.pack_forget()
                return
            cond_frame.pack(fill="x", pady=12)
            self.make_label(cond_frame, self.tr("tenant_subtype"), size=10, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start)
            st_row = tk.Frame(cond_frame, bg=p["surface_muted"])
            st_row.pack(anchor=self.a_start, pady=(4, 10))
            for val, lbl in [("student", self.tr("student")), ("worker", self.tr("worker")), ("foreign_guest", self.tr("foreign_guest"))]:
                tk.Radiobutton(
                    st_row,
                    text=self.txt(lbl),
                    variable=subtype_v,
                    value=val,
                    command=refresh_conditional,
                    bg=p["surface_muted"],
                    fg=p["text"],
                    selectcolor=p["surface_muted"],
                    font=self._font(10, "normal", lbl),
                ).pack(side=self.s_start, padx=8)

            sub = subtype_v.get()
            if sub == "student":
                self.make_label(cond_frame, self.tr("university"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start)
                self.make_entry(cond_frame, textvariable=uni_v).pack(fill="x", ipady=5, pady=(3, 8))
                self.make_label(cond_frame, self.tr("major"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start)
                self.make_entry(cond_frame, textvariable=major_v).pack(fill="x", ipady=5, pady=(3, 0))
            elif sub == "worker":
                self.make_label(cond_frame, self.tr("workplace"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start)
                self.make_entry(cond_frame, textvariable=work_v).pack(fill="x", ipady=5, pady=(3, 0))
            else:
                self.make_label(cond_frame, self.tr("nationality"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start)
                self.make_entry(cond_frame, textvariable=nat_v).pack(fill="x", ipady=5, pady=(3, 8))
                self.make_label(cond_frame, self.tr("pref_lang"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start)
                ttk.Combobox(cond_frame, textvariable=pref_lang_v, values=["en", "ar"], state="readonly").pack(anchor=self.a_start, pady=(3, 0))

        refresh_conditional()

        tk.Label(card, textvariable=err_v, bg=p["surface"], fg=p["danger"], font=self._font(9, "bold"), anchor=self.a_start).pack(fill="x", pady=(8, 6))

        def submit_reg() -> None:
            res = self.service.register(
                {
                    "full_name": name_v.get(),
                    "email": email_v.get(),
                    "phone": phone_v.get(),
                    "password": pw_v.get(),
                    "confirm_password": cpw_v.get(),
                    "role": role_v.get(),
                    "subtype": subtype_v.get() if role_v.get() == "tenant" else None,
                    "university": uni_v.get(),
                    "major": major_v.get(),
                    "workplace": work_v.get(),
                    "nationality": nat_v.get(),
                    "preferred_language": pref_lang_v.get(),
                }
            )
            if not res.ok:
                err_v.set(self.txt(res.message))
                return
            self.current_user = res.data
            self.show_toast(res.message, "success")
            if self.current_user.role == "tenant":
                self.navigate("tenant_onboarding")
            else:
                self.navigate("host_dashboard")

        self.make_button(card, self.tr("create_account"), submit_reg, variant="primary", pady=11, font_size=11, radius=12).pack(fill="x", pady=(6, 0))

    # ------------------------------------------------------------------
    # SCREEN 3 — TENANT PREFERENCES ONBOARDING
    # ------------------------------------------------------------------
    def _render_onboarding_screen(self) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None
        prefs = self.service.get_preferences(user.id)

        scroll = ScrollableFrame(self.root_container, bg=p["bg"])
        scroll.pack(fill="both", expand=True)
        outer = scroll.inner

        card = self.make_card(outer, padx=32, pady=28, bg=p["surface"], outer_bg=p["bg"], radius=18)
        card.pack(padx=110, pady=28, fill="x")

        self.make_label(card, self.tr("onboard_title"), size=18, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
        sub_msg = (
            f"Welcome, {user.full_name}. Set your preferences for deterministic Match Scores—you can skip optional fields and edit anytime."
            if self.lang == "en"
            else f"مرحباً {user.full_name}. حدد تفضيلاتك لحساب نسبة التوافق بدقة—يمكنك تخطي الحقول الاختيارية وتعديلها لاحقاً."
        )
        self.make_label(card, sub_msg, size=10, fg=p["text_sec"], bg=p["surface"], wraplength=820).pack(anchor=self.a_start, pady=(4, 18))

        city_v = tk.StringVar(value=prefs.preferred_city or "Benha")
        neigh_v = tk.StringVar(value=prefs.preferred_neighborhood)
        min_b_v = tk.StringVar(value=str(prefs.min_budget))
        max_b_v = tk.StringVar(value=str(prefs.max_budget))
        furn_v = tk.StringVar(value=prefs.furnishing or "furnished")
        bed_v = tk.StringVar(value=str(prefs.bedrooms))
        bath_v = tk.StringVar(value=str(prefs.bathrooms))
        dur_v = tk.StringVar(value=prefs.stay_duration)
        dist_v = tk.StringVar(value=prefs.distance_preference)
        uni_v = tk.StringVar(value=prefs.university or user.university)
        uni_dist_v = tk.StringVar(value=prefs.university_distance or "Walking distance (< 15 min)")
        work_v = tk.StringVar(value=prefs.workplace or user.workplace)
        work_dist_v = tk.StringVar(value=prefs.workplace_distance or "Short transit (< 25 min)")
        nat_v = tk.StringVar(value=prefs.nationality or user.nationality)
        plang_v = tk.StringVar(value=prefs.preferred_language or user.preferred_language or "en")

        type_vars = {pt: tk.BooleanVar(value=(pt in prefs.property_types)) for pt in PROPERTY_TYPES}
        fac_vars = {f: tk.BooleanVar(value=(f in prefs.facilities)) for f in FACILITIES_LIST}

        grid = tk.Frame(card, bg=p["surface"])
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        def field_box(r: int, c: int, title: str) -> tk.Frame:
            col = (1 - c) if self.is_rtl else c
            f = tk.Frame(grid, bg=p["surface"])
            f.grid(row=r, column=col, sticky="ew", padx=8, pady=6)
            self.make_label(f, title, size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
            return f

        f_city = field_box(0, 0, self.tr("pref_city"))
        city_cb = ttk.Combobox(f_city, textvariable=city_v, values=[""] + CITIES, state="readonly")
        city_cb.pack(fill="x", pady=3)

        f_neigh = field_box(0, 1, self.tr("pref_neigh"))
        neigh_cb = ttk.Combobox(f_neigh, textvariable=neigh_v, values=[""] + NEIGHBORHOODS_BY_CITY.get(city_v.get(), []))
        neigh_cb.pack(fill="x", pady=3)
        city_cb.bind("<<ComboboxSelected>>", lambda _e: neigh_cb.configure(values=[""] + NEIGHBORHOODS_BY_CITY.get(city_v.get(), [])))

        f_min = field_box(1, 0, self.tr("min_budget"))
        self.make_entry(f_min, textvariable=min_b_v).pack(fill="x", ipady=5, pady=3)
        f_max = field_box(1, 1, self.tr("max_budget"))
        self.make_entry(f_max, textvariable=max_b_v).pack(fill="x", ipady=5, pady=3)

        f_bed = field_box(2, 0, self.tr("min_bed"))
        ttk.Combobox(f_bed, textvariable=bed_v, values=["1", "2", "3", "4"], state="readonly").pack(fill="x", pady=3)
        f_bath = field_box(2, 1, self.tr("min_bath"))
        ttk.Combobox(f_bath, textvariable=bath_v, values=["1", "2", "3"], state="readonly").pack(fill="x", pady=3)

        f_dur = field_box(3, 0, self.tr("stay_dur"))
        ttk.Combobox(f_dur, textvariable=dur_v, values=STAY_DURATIONS, state="readonly").pack(fill="x", pady=3)
        f_furn = field_box(3, 1, self.tr("furn_pref"))
        ttk.Combobox(f_furn, textvariable=furn_v, values=["furnished", "unfurnished", "any"], state="readonly").pack(fill="x", pady=3)

        sub_box = self.make_card(card, padx=14, pady=12, bg=p["surface_muted"], outer_bg=p["surface"], radius=12)
        sub_box.pack(fill="x", pady=12)
        if user.subtype == "student":
            self.make_label(sub_box, self.tr("student"), size=10, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(anchor=self.a_start)
            self.make_label(sub_box, self.tr("university"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(6, 2))
            self.make_entry(sub_box, textvariable=uni_v).pack(fill="x", ipady=5)
            self.make_label(sub_box, self.tr("dist_pref"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(8, 2))
            ttk.Combobox(sub_box, textvariable=uni_dist_v, values=DISTANCE_PREFERENCES, state="readonly").pack(fill="x")
        elif user.subtype == "worker":
            self.make_label(sub_box, self.tr("worker"), size=10, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(anchor=self.a_start)
            self.make_label(sub_box, self.tr("workplace"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(6, 2))
            self.make_entry(sub_box, textvariable=work_v).pack(fill="x", ipady=5)
            self.make_label(sub_box, self.tr("dist_pref"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(8, 2))
            ttk.Combobox(sub_box, textvariable=work_dist_v, values=DISTANCE_PREFERENCES, state="readonly").pack(fill="x")
        else:
            self.make_label(sub_box, self.tr("foreign_guest"), size=10, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(anchor=self.a_start)
            self.make_label(sub_box, self.tr("nationality"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(6, 2))
            self.make_entry(sub_box, textvariable=nat_v).pack(fill="x", ipady=5)
            self.make_label(sub_box, self.tr("pref_lang"), size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(8, 2))
            ttk.Combobox(sub_box, textvariable=plang_v, values=["en", "ar"], state="readonly").pack(fill="x")

        self.make_label(card, self.tr("pref_types"), size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(6, 4))
        pt_frame = tk.Frame(card, bg=p["surface"])
        pt_frame.pack(fill="x", pady=(0, 10))
        for idx, pt in enumerate(PROPERTY_TYPES):
            col = (2 - (idx % 3)) if self.is_rtl else (idx % 3)
            pt_frame.grid_columnconfigure(idx % 3, weight=1)
            lbl_t = localize_type(pt, self.lang)
            tk.Checkbutton(
                pt_frame,
                text=self.txt(lbl_t),
                variable=type_vars[pt],
                bg=p["surface"],
                fg=p["text"],
                selectcolor=p["surface"],
                font=self._font(9, "normal", lbl_t),
            ).grid(row=idx // 3, column=col, sticky=self.a_start, padx=6, pady=2)

        self.make_label(card, self.tr("pref_facilities"), size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(6, 4))
        fac_frame = tk.Frame(card, bg=p["surface"])
        fac_frame.pack(fill="x", pady=(0, 16))
        for idx, fac in enumerate(FACILITIES_LIST):
            col = (3 - (idx % 4)) if self.is_rtl else (idx % 4)
            fac_frame.grid_columnconfigure(idx % 4, weight=1)
            tk.Checkbutton(
                fac_frame,
                text=fac,
                variable=fac_vars[fac],
                bg=p["surface"],
                fg=p["text"],
                selectcolor=p["surface"],
                font=self._font(9),
            ).grid(row=idx // 4, column=col, sticky=self.a_start, padx=6, pady=2)

        actions = tk.Frame(card, bg=p["surface"])
        actions.pack(fill="x", pady=(8, 0))

        def save_prefs(completed: bool) -> None:
            try:
                min_b = int(min_b_v.get() or 0)
                max_b = int(max_b_v.get() or 0)
            except ValueError:
                self.show_toast("Budget values must be valid numbers.", "error")
                return
            res = self.service.save_preferences(
                user.id,
                {
                    "preferred_city": city_v.get(),
                    "preferred_neighborhood": neigh_v.get(),
                    "min_budget": min_b,
                    "max_budget": max_b,
                    "property_types": [k for k, v in type_vars.items() if v.get()],
                    "furnishing": furn_v.get(),
                    "bedrooms": int(bed_v.get() or 1),
                    "bathrooms": int(bath_v.get() or 1),
                    "stay_duration": dur_v.get(),
                    "distance_preference": uni_dist_v.get() if user.subtype == "student" else work_dist_v.get() if user.subtype == "worker" else dist_v.get(),
                    "facilities": [k for k, v in fac_vars.items() if v.get()],
                    "university": uni_v.get(),
                    "university_distance": uni_dist_v.get(),
                    "workplace": work_v.get(),
                    "workplace_distance": work_dist_v.get(),
                    "nationality": nat_v.get(),
                    "preferred_language": plang_v.get(),
                    "onboarding_completed": completed,
                },
            )
            if not res.ok:
                self.show_toast(res.message, "error")
                return
            self.current_user = self.service.get_user(user.id)
            self.show_toast(res.message, "success")
            self.navigate("tenant_home")

        self.make_button(actions, self.tr("skip_now"), lambda: save_prefs(True), variant="secondary").pack(side=self.s_start)
        self.make_button(actions, self.tr("save_explore"), lambda: save_prefs(True), variant="primary").pack(side=self.s_end)

    # ------------------------------------------------------------------
    # APPLICATION SHELL (SIDEBAR + TOPBAR + MAIN VIEWPORT, MIRRORED FOR RTL)
    # ------------------------------------------------------------------
    def _render_app_shell(self) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        sig = (user.id, user.role, user.full_name, user.subtype, self.lang, self.theme_name)
        existing_host = self._shell_refs.get("content_host")
        rebuild_shell = self._shell_signature != sig or not existing_host or not existing_host.winfo_exists()

        if rebuild_shell:
            self._clear_container(self.root_container)
            self._shell_refs.clear()

            shell = tk.Frame(self.root_container, bg=p["bg"])
            shell.pack(fill="both", expand=True)

            # 1. Sidebar (left in LTR, right in RTL)
            sidebar = tk.Frame(shell, width=252, bg=p["sidebar"], highlightthickness=1, highlightbackground=p["border"])
            sidebar.pack(side=self.s_start, fill="y")
            sidebar.pack_propagate(False)

            brand_box = tk.Frame(sidebar, bg=p["sidebar"], padx=18, pady=18)
            brand_box.pack(fill="x")
            self.make_label(brand_box, self.tr("brand_name"), size=17, weight="bold", fg=p["primary"], bg=p["sidebar"]).pack(anchor=self.a_start)
            self.make_label(brand_box, self.tr("brand_sub"), size=9, fg=p["text_sec"], bg=p["sidebar"]).pack(anchor=self.a_start)

            nav_frame = tk.Frame(sidebar, bg=p["sidebar"], padx=12)
            nav_frame.pack(fill="x", pady=(4, 12))

            # Bottom Profile + Utility Controls
            bottom_box = tk.Frame(sidebar, bg=p["sidebar"], padx=12, pady=12)
            bottom_box.pack(side="bottom", fill="x")

            prof_card = self.make_card(bottom_box, padx=10, pady=10, bg=p["surface"], outer_bg=p["sidebar"], radius=12)
            prof_card.pack(fill="x", pady=(0, 10))
            prof_row = tk.Frame(prof_card, bg=p["surface"])
            prof_row.pack(fill="x")
            self.make_avatar(prof_row, user.full_name, size=34).pack(side=self.s_start, padx=6)
            p_txt = tk.Frame(prof_row, bg=p["surface"])
            p_txt.pack(side=self.s_start, fill="x", expand=True)
            self.make_label(p_txt, user.full_name, size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
            role_desc = self.tr(user.role) + (f" · {self.tr(user.subtype)}" if user.subtype else "")
            self.make_label(p_txt, role_desc, size=8, weight="bold", fg=p["primary"], bg=p["surface"]).pack(anchor=self.a_start)

            util_row = tk.Frame(bottom_box, bg=p["sidebar"])
            util_row.pack(fill="x", pady=(0, 6))
            self.make_button(util_row, self.tr("switch_lang_btn"), self.toggle_language, variant="secondary", padx=8, pady=5, font_size=8, radius=10).pack(side=self.s_start, expand=True, fill="x", padx=2)
            self.make_button(
                util_row,
                self.tr("dark") if self.theme_name == "light" else self.tr("light"),
                self.toggle_theme,
                variant="secondary",
                padx=8,
                pady=5,
                font_size=8,
                radius=10,
            ).pack(side=self.s_start, expand=True, fill="x", padx=2)

            self.make_button(bottom_box, self.tr("reset_demo"), self._confirm_reset_demo, variant="secondary", pady=5, font_size=9, radius=10).pack(fill="x", pady=(0, 6))
            self.make_button(bottom_box, self.tr("logout"), self._logout, variant="danger", pady=6, font_size=9, radius=10).pack(fill="x")

            # 2. Main Column (Topbar + Scrollable Viewport)
            right_col = tk.Frame(shell, bg=p["bg"])
            right_col.pack(side=self.s_start, fill="both", expand=True)

            self._render_topbar(right_col, user)

            main_scroll = ScrollableFrame(right_col, bg=p["bg"])
            main_scroll.pack(fill="both", expand=True)
            content = main_scroll.inner

            self._shell_signature = sig
            self._shell_refs["nav_frame"] = nav_frame
            self._shell_refs["main_scroll"] = main_scroll
            self._shell_refs["content_host"] = content
            self._shell_refs["last_nav_state"] = None
            self._shell_refs["last_badge_state"] = None
        else:
            nav_frame = self._shell_refs["nav_frame"]
            main_scroll = self._shell_refs["main_scroll"]
            content = self._shell_refs["content_host"]

        # Refresh sidebar nav buttons only when active view or compare count changed
        nav_state = (self.current_view, len(self.compare_ids), self.lang, self.theme_name)
        if self._shell_refs.get("last_nav_state") != nav_state:
            self._shell_refs["last_nav_state"] = nav_state
            self._clear_container(nav_frame)
            for view_key, label_key in self._get_nav_items(user.role):
                active = self.current_view == view_key
                label_text = self.tr(label_key)
                if view_key == "compare":
                    label_text = f"{label_text} ({len(self.compare_ids)})"
                self.make_button(
                    nav_frame,
                    label_text,
                    lambda v=view_key: self.navigate(v),
                    variant="primary" if active else "ghost",
                    padx=12,
                    pady=8,
                    font_size=10,
                    radius=11,
                ).pack(fill="x", pady=2)

        # Update topbar title & badges without rebuilding search box
        self._update_topbar_chrome(user)

        # Save or reset scroll position cleanly
        prev_y = 0.0
        if self._preserve_scroll_once:
            try:
                prev_y = main_scroll.canvas.yview()[0]
            except Exception:
                prev_y = 0.0

        self._clear_container(content)
        v = self.current_view
        if v == "tenant_home":
            self._render_tenant_home(content)
        elif v == "find_home":
            self._render_find_home(content)
        elif v == "property_details":
            self._render_property_details(content)
        elif v == "compare":
            self._render_compare_screen(content)
        elif v == "favorites":
            self._render_favorites_screen(content)
        elif v == "tenant_requests":
            self._render_tenant_requests(content)
        elif v == "profile":
            self._render_profile_settings(content)
        elif v == "host_dashboard":
            self._render_host_dashboard(content)
        elif v == "host_add_property":
            self._render_host_property_form(content)
        elif v == "host_manage_properties":
            self._render_host_manage_properties(content)
        elif v == "host_requests":
            self._render_host_requests(content)
        elif v == "admin_dashboard":
            self._render_admin_dashboard(content)
        elif v == "admin_users":
            self._render_admin_users(content)
        elif v == "admin_properties":
            self._render_admin_properties(content)
        else:
            self._render_tenant_home(content)

        if self._preserve_scroll_once:
            self._preserve_scroll_once = False
            self.after_idle(lambda: main_scroll.canvas.winfo_exists() and main_scroll.canvas.yview_moveto(prev_y))
        else:
            main_scroll.canvas.yview_moveto(0.0)

    def _get_nav_items(self, role: str) -> List[Tuple[str, str]]:
        if role == "host":
            return [
                ("host_dashboard", "nav_host_dash"),
                ("host_add_property", "nav_host_add"),
                ("host_manage_properties", "nav_host_manage"),
                ("host_requests", "nav_host_requests"),
                ("profile", "nav_profile"),
            ]
        if role == "admin":
            return [
                ("admin_dashboard", "nav_admin_dash"),
                ("admin_users", "nav_admin_users"),
                ("admin_properties", "nav_admin_props"),
                ("profile", "nav_profile"),
            ]
        return [
            ("tenant_home", "nav_home"),
            ("find_home", "nav_find"),
            ("compare", "nav_compare"),
            ("favorites", "nav_favorites"),
            ("tenant_requests", "nav_requests"),
            ("tenant_onboarding", "nav_preferences"),
            ("profile", "nav_profile"),
        ]

    def _render_topbar(self, parent: tk.Widget, user: User) -> None:
        p = self.palette
        bar = tk.Frame(parent, bg=p["surface"], height=64, padx=24, highlightthickness=1, highlightbackground=p["border"])
        bar.pack(fill="x")
        bar.pack_propagate(False)

        title_lbl = self.make_label(bar, "MASKAN", size=14, weight="bold", fg=p["text"], bg=p["surface"])
        title_lbl.pack(side=self.s_start, pady=16)

        right_zone = tk.Frame(bar, bg=p["surface"])
        right_zone.pack(side=self.s_end, pady=12)

        if user.role == "tenant":
            q_var = tk.StringVar(value=self.filter_vars["search"])
            q_entry = self.make_entry(right_zone, textvariable=q_var, width=22)
            q_entry.pack(side=self.s_start, ipady=5, padx=4)

            def quick_go() -> None:
                self.filter_vars["search"] = q_var.get()
                self.navigate("find_home")

            q_entry.bind("<Return>", lambda _e: quick_go())
            self.make_button(right_zone, self.tr("search_btn"), quick_go, variant="secondary", padx=10, pady=5, font_size=9, radius=10).pack(side=self.s_start, padx=4)

        badge_zone = tk.Frame(right_zone, bg=p["surface"])
        badge_zone.pack(side=self.s_start)

        self._shell_refs["topbar_title_lbl"] = title_lbl
        self._shell_refs["topbar_badge_zone"] = badge_zone

    def _update_topbar_chrome(self, user: User) -> None:
        title_lbl = self._shell_refs.get("topbar_title_lbl")
        badge_zone = self._shell_refs.get("topbar_badge_zone")
        if title_lbl and title_lbl.winfo_exists():
            title_map = {
                "tenant_home": self.tr("nav_home"),
                "find_home": self.tr("nav_find"),
                "property_details": self.tr("prop_details"),
                "compare": self.tr("nav_compare"),
                "favorites": self.tr("nav_favorites"),
                "tenant_requests": self.tr("nav_requests"),
                "profile": self.tr("nav_profile"),
                "host_dashboard": self.tr("nav_host_dash"),
                "host_add_property": self.tr("edit_prop_title") if self.editing_property_id else self.tr("nav_host_add"),
                "host_manage_properties": self.tr("nav_host_manage"),
                "host_requests": self.tr("nav_host_requests"),
                "admin_dashboard": self.tr("nav_admin_dash"),
                "admin_users": self.tr("nav_admin_users"),
                "admin_properties": self.tr("nav_admin_props"),
            }
            new_title = title_map.get(self.current_view, "MASKAN")
            title_lbl.configure(text=self.txt(new_title), font=self._font(14, "bold", new_title))

        if not badge_zone or not badge_zone.winfo_exists():
            return
        notifs = self.service.get_notifications(user.id)
        unread = sum(1 for n in notifs if not n["is_read"])
        pending_cnt = self.service.get_admin_stats()["pending_verifications"] if user.role == "admin" else 0
        badge_state = (unread, len(self.compare_ids), pending_cnt, user.role, self.lang, self.theme_name)
        if self._shell_refs.get("last_badge_state") == badge_state:
            return
        self._shell_refs["last_badge_state"] = badge_state
        self._clear_container(badge_zone)

        notif_label = f"{self.tr('notifications')} ({unread})" if unread else self.tr("notifications")
        self.make_button(badge_zone, notif_label, self._open_notifications_dialog, variant="secondary", padx=10, pady=5, font_size=9, radius=10).pack(side=self.s_start, padx=4)

        if user.role == "tenant":
            self.make_button(
                badge_zone,
                f"{self.tr('compare')} ({len(self.compare_ids)})",
                lambda: self.navigate("compare"),
                variant="primary",
                padx=12,
                pady=5,
                font_size=9,
                radius=10,
            ).pack(side=self.s_start, padx=4)
        elif user.role == "host":
            self.make_button(
                badge_zone,
                f"+ {self.tr('nav_host_add')}",
                lambda: self.navigate("host_add_property"),
                variant="primary",
                padx=12,
                pady=5,
                font_size=9,
                radius=10,
            ).pack(side=self.s_start, padx=4)
        else:
            self.make_button(
                badge_zone,
                f"{self.tr('pending_ver')} ({pending_cnt})",
                lambda: self.navigate("admin_properties"),
                variant="primary",
                padx=12,
                pady=5,
                font_size=9,
                radius=10,
            ).pack(side=self.s_start, padx=4)

    def _open_notifications_dialog(self) -> None:
        if not self.current_user:
            return
        p = self.palette
        notifs = self.service.get_notifications(self.current_user.id)
        self.service.mark_notifications_read(self.current_user.id)

        dlg = tk.Toplevel(self)
        dlg.title(self.tr("notifications"))
        dlg.geometry("460x420")
        dlg.configure(bg=p["bg"])

        self.make_label(dlg, self.tr("notifications"), size=13, weight="bold", fg=p["text"], bg=p["bg"], padx=16, pady=12).pack(anchor=self.a_start)
        scr = ScrollableFrame(dlg, bg=p["bg"])
        scr.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        if not notifs:
            self.make_label(scr.inner, "No notifications yet." if self.lang == "en" else "لا توجد إشعارات حالياً.", size=10, fg=p["text_sec"], bg=p["bg"]).pack(pady=24)
        else:
            for n in notifs:
                card = self.make_card(scr.inner, padx=12, pady=10, bg=p["surface"], outer_bg=p["bg"], radius=12)
                card.pack(fill="x", pady=5)
                title = n["title_ar"] if self.lang == "ar" and n["title_ar"] else n["title"]
                body = n["body_ar"] if self.lang == "ar" and n["body_ar"] else n["body"]
                self.make_label(card, title, size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
                self.make_label(card, body, size=9, fg=p["text_sec"], bg=p["surface"], wraplength=370).pack(anchor=self.a_start, pady=(2, 4))
                self.make_label(card, n["created_at"], size=8, fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start)

        dlg.protocol("WM_DELETE_WINDOW", lambda: (dlg.destroy(), self.render()))

    def _confirm_reset_demo(self) -> None:
        msg = (
            "Reset all SQLite listings, favorites, users, and rental requests back to initial Egyptian demo data?"
            if self.lang == "en"
            else "هل تريد إعادة ضبط جميع البيانات التجريبية في قاعدة البيانات؟"
        )
        if messagebox.askyesno(self.tr("reset_demo"), msg):
            self.service.reset_demo_data()
            self.compare_ids.clear()
            self._shell_signature = None
            if self.current_user:
                refreshed = self.service.get_user(self.current_user.id) or self.service.login("tenant@maskan.demo", "Maskan2026!").data
                self.current_user = refreshed
            self.show_toast("Demo SQLite dataset restored.", "success")
            self.render()

    def _logout(self) -> None:
        self.current_user = None
        self.compare_ids.clear()
        self.current_view = "login"
        self._shell_signature = None
        self.render()

    # ------------------------------------------------------------------
    # REUSABLE MODERN ROUNDED PROPERTY CARD
    # ------------------------------------------------------------------
    def _render_property_card(
        self,
        parent: tk.Widget,
        prop: Property,
        breakdown: Optional[MatchBreakdown] = None,
        list_mode: bool = False,
    ) -> tk.Frame:
        p = self.palette
        user = self.current_user
        fav_ids = self.service.get_favorite_ids(user.id) if user else []
        is_fav = prop.id in fav_ids
        is_cmp = prop.id in self.compare_ids

        card = self.make_card(parent, padx=16, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)

        if list_mode:
            vis_col = 1 if self.is_rtl else 0
            info_col = 0 if self.is_rtl else 1
            card.grid_columnconfigure(info_col, weight=1)
            vis = self.render_property_visual(card, prop, width=230, height=150)
            vis.grid(row=0, column=vis_col, rowspan=4, sticky="n", padx=(14 if self.is_rtl else 0, 0 if self.is_rtl else 16))
            info_parent = tk.Frame(card, bg=p["surface"])
            info_parent.grid(row=0, column=info_col, sticky="nsew")
        else:
            vis = self.render_property_visual(card, prop, width=300, height=172)
            vis.pack(fill="x", pady=(0, 12))
            info_parent = card

        # Three visually separate modern chips: Match Score · Verification · Availability
        ind_row = tk.Frame(info_parent, bg=p["surface"])
        ind_row.pack(fill="x", pady=(0, 8))

        if breakdown is not None:
            self.make_chip(ind_row, f"{breakdown.total}% {self.tr('match_score')}", p["surface_muted"], p["primary"]).pack(side=self.s_start, padx=3)

        ver_colors = {
            "verified": (p["success_bg"], p["success"]),
            "pending": (p["warning_bg"], p["warning"]),
            "rejected": (p["danger_bg"], p["danger"]),
        }
        v_bg, v_fg = ver_colors.get(prop.verification_status, (p["neutral_bg"], p["text_sec"]))
        self.make_chip(ind_row, self.tr(prop.verification_status), v_bg, v_fg).pack(side=self.s_start, padx=3)

        av_bg, av_fg = (
            (p["success_bg"], p["success"])
            if prop.availability_status == "available"
            else (p["danger_bg"], p["danger"])
        )
        self.make_chip(ind_row, self.tr(prop.availability_status), av_bg, av_fg).pack(side=self.s_start, padx=3)

        # Title & Location & Price
        self.make_label(
            info_parent,
            prop.display_title(self.lang),
            size=11,
            weight="bold",
            fg=p["text"],
            bg=p["surface"],
            wraplength=290 if not list_mode else 500,
        ).pack(fill="x")

        self.make_label(
            info_parent,
            f"{prop.neighborhood}، {localize_city(prop.city, self.lang)}" if self.is_rtl else f"{prop.neighborhood}, {prop.city}",
            size=9,
            fg=p["text_sec"],
            bg=p["surface"],
        ).pack(fill="x", pady=(3, 4))

        self.make_label(
            info_parent,
            f"{prop.monthly_rent:,} {self.tr('egp_month')}",
            size=13,
            weight="bold",
            fg=p["primary"],
            bg=p["surface"],
        ).pack(fill="x", pady=(2, 4))

        meta = f"{localize_type(prop.property_type, self.lang)} · {prop.bedrooms} {self.tr('bedrooms')} · {self.tr(prop.furnishing)}"
        self.make_label(info_parent, meta, size=9, fg=p["text_sec"], bg=p["surface"]).pack(fill="x", pady=(0, 10))

        # Action Row
        acts = tk.Frame(info_parent, bg=p["surface"])
        acts.pack(fill="x")
        self.make_button(
            acts,
            self.tr("view_details"),
            lambda pid=prop.id: self.navigate("property_details", property_id=pid),
            variant="primary",
            padx=11,
            pady=5,
            font_size=9,
            radius=10,
        ).pack(side=self.s_start, padx=2)

        if user and user.role == "tenant":
            self.make_button(
                acts,
                f"♥ {self.tr('favorited')}" if is_fav else f"♡ {self.tr('favorite')}",
                lambda pid=prop.id: self._toggle_fav(pid),
                variant="secondary",
                padx=9,
                pady=5,
                font_size=9,
                radius=10,
            ).pack(side=self.s_start, padx=4)

            self.make_button(
                acts,
                f"✓ {self.tr('compared')}" if is_cmp else self.tr("compare"),
                lambda pid=prop.id: self._toggle_compare(pid),
                variant="secondary",
                padx=9,
                pady=5,
                font_size=9,
                radius=10,
            ).pack(side=self.s_start, padx=2)

        return card

    def _toggle_fav(self, property_id: int) -> None:
        if not self.current_user:
            return
        res = self.service.toggle_favorite(self.current_user.id, property_id)
        self.show_toast(res.message, "success" if res.ok else "error")
        self._preserve_scroll_once = True
        self.render()

    def _toggle_compare(self, property_id: int) -> None:
        if property_id in self.compare_ids:
            self.compare_ids.remove(property_id)
            self.show_toast("Removed from comparison.", "info")
        else:
            if len(self.compare_ids) >= 4:
                self.show_toast("You can compare up to 4 properties at once.", "error")
                return
            self.compare_ids.append(property_id)
            self.show_toast(f"Added to compare ({len(self.compare_ids)}/4).", "success")
        self._preserve_scroll_once = True
        self.render()

    # ------------------------------------------------------------------
    # SCREEN 4 — TENANT HOME DASHBOARD
    # ------------------------------------------------------------------
    def _render_tenant_home(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None
        prefs = self.service.get_preferences(user.id)
        fav_ids = self.service.get_favorite_ids(user.id)

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        # 1. Welcome Hero Card + Search
        hero = self.make_card(wrap, padx=24, pady=22, bg=p["surface"], outer_bg=p["bg"], radius=18)
        hero.pack(fill="x", pady=(0, 18))

        welcome_msg = f"Welcome home, {user.full_name}" if self.lang == "en" else f"أهلاً بك في مسكن، {user.full_name}"
        self.make_label(hero, welcome_msg, size=18, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
        self.make_label(hero, f"{self.tr('slogan')}  ·  {self.tr('closing')}", size=10, fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start, pady=(4, 16))

        search_row = tk.Frame(hero, bg=p["surface"])
        search_row.pack(fill="x", pady=(0, 12))
        s_var = tk.StringVar(value=self.filter_vars["search"])
        s_entry = self.make_entry(search_row, textvariable=s_var, width=48)
        s_entry.pack(side=self.s_start, fill="x", expand=True, ipady=8, padx=4)

        def run_main_search() -> None:
            self.filter_vars["search"] = s_var.get()
            self.navigate("find_home")

        s_entry.bind("<Return>", lambda _e: run_main_search())
        self.make_button(search_row, self.tr("search_btn"), run_main_search, variant="primary", padx=18, pady=8, radius=10).pack(side=self.s_start, padx=4)
        self.make_button(search_row, f"{self.tr('nav_favorites')} ({len(fav_ids)})", lambda: self.navigate("favorites"), variant="secondary", pady=8, radius=10).pack(side=self.s_start, padx=4)
        self.make_button(search_row, f"{self.tr('compare')} ({len(self.compare_ids)})", lambda: self.navigate("compare"), variant="secondary", pady=8, radius=10).pack(side=self.s_start, padx=4)

        # Quick Filter Pills
        qf_row = tk.Frame(hero, bg=p["surface"])
        qf_row.pack(fill="x")
        self.make_label(qf_row, self.tr("quick_filters"), size=9, weight="bold", fg=p["text_sec"], bg=p["surface"]).pack(side=self.s_start, padx=4)
        quick_opts = [
            (localize_city("Benha", self.lang), {"city": "Benha"}),
            (localize_city("Cairo", self.lang), {"city": "Cairo"}),
            (localize_city("Giza", self.lang), {"city": "Giza"}),
            (localize_city("Alexandria", self.lang), {"city": "Alexandria"}),
            (self.tr("furnished"), {"furnishing": "furnished"}),
            ("≤ 4,500 EGP" if self.lang == "en" else "أقل من 4500 ج.م", {"max_rent": "4500"}),
        ]
        for label, patch in quick_opts:
            def apply_qf(pt: Dict[str, Any] = patch) -> None:
                self.filter_vars["city"] = "All"
                self.filter_vars["furnishing"] = "All"
                self.filter_vars["max_rent"] = ""
                self.filter_vars.update(pt)
                self.navigate("find_home")

            self.make_button(qf_row, label, apply_qf, variant="secondary", padx=12, pady=4, font_size=9, radius=14).pack(side=self.s_start, padx=3)

        # 2. Smart AI Accommodation Assistant
        ai_card = self.make_card(wrap, padx=22, pady=18, bg=p["surface_muted"], outer_bg=p["bg"], radius=16)
        ai_card.pack(fill="x", pady=(0, 18))

        self.make_label(ai_card, self.tr("ai_title"), size=13, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(anchor=self.a_start)
        self.make_label(ai_card, self.tr("ai_subtitle"), size=9, fg=p["text_sec"], bg=p["surface_muted"], wraplength=880).pack(anchor=self.a_start, pady=(2, 10))

        ai_input_row = tk.Frame(ai_card, bg=p["surface_muted"])
        ai_input_row.pack(fill="x", pady=(0, 8))
        default_ai_q = (
            "I need a furnished room near Benha University with a budget of 4000 EGP."
            if self.lang == "en"
            else "أريد غرفة مفروشة قرب جامعة بنها بميزانية 4000 جنيه"
        )
        ai_initial = self.ai_search_state["query"] or (default_ai_q if self.lang == "en" else "")
        ai_q_var = tk.StringVar(value=ai_initial)
        ai_entry = self.make_entry(ai_input_row, textvariable=ai_q_var, width=60)
        ai_entry.pack(side=self.s_start, fill="x", expand=True, ipady=7, padx=4)

        ai_results_box = tk.Frame(ai_card, bg=p["surface_muted"])
        ai_results_box.pack(fill="x")

        def render_ai_output() -> None:
            self._clear_container(ai_results_box)
            res = self.ai_search_state.get("result")
            if not res:
                return
            if res.get("fallback_notice"):
                self.make_label(ai_results_box, res["fallback_notice"], size=9, weight="bold", fg=p["warning"], bg=p["warning_bg"], padx=10, pady=6, wraplength=860).pack(fill="x", pady=(4, 6))
            self.make_label(ai_results_box, res.get("reply", ""), size=10, weight="bold", fg=p["text"], bg=p["surface_muted"], wraplength=880).pack(anchor=self.a_start, pady=(2, 8))

            reasons = res.get("reasons") or {}
            for pid in res.get("matched_ids", []):
                prop = self.service.get_property(int(pid))
                if not prop:
                    continue
                row = self.make_card(ai_results_box, padx=14, pady=10, bg=p["surface"], outer_bg=p["surface_muted"], radius=12)
                row.pack(fill="x", pady=4)
                summary = f"{prop.display_title(self.lang)} — {prop.monthly_rent:,} {self.tr('egp_month')} ({localize_city(prop.city, self.lang)}, {prop.neighborhood})"
                self.make_label(row, summary, size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)
                reason_txt = reasons.get(str(pid), "")
                if reason_txt:
                    self.make_label(row, f"  |  {reason_txt}", size=9, fg=p["text_sec"], bg=p["surface"]).pack(side=self.s_start)
                self.make_button(row, self.tr("view_details"), lambda p_id=prop.id: self.navigate("property_details", property_id=p_id), variant="primary", padx=10, pady=4, font_size=9, radius=10).pack(side=self.s_end)

        def run_ai_query() -> None:
            q_text = ai_q_var.get().strip()
            if not q_text and self.lang == "ar":
                q_text = default_ai_q
            if not q_text:
                self.show_toast("Please enter a query.", "error")
                return
            self.ai_search_state["query"] = q_text
            all_props = self.service.list_all_properties()
            self.ai_search_state["result"] = AiAssistantService.smart_search(q_text, all_props, self.lang)
            render_ai_output()

        self.make_button(ai_input_row, self.tr("ai_ask"), run_ai_query, variant="primary", padx=14, pady=7, radius=10).pack(side=self.s_start, padx=4)
        ai_entry.bind("<Return>", lambda _e: run_ai_query())
        render_ai_output()

        # 3. Best Matches & Recently Added
        best = self.service.discover_properties(prefs, {"sort_by": "best_match"})
        self._render_property_section(wrap, self.tr("best_matches"), best[:3])

        recent = self.service.discover_properties(prefs, {"sort_by": "recently_added"})
        self._render_property_section(wrap, self.tr("recently_added"), recent[:3])

        # 4. Popular Egyptian Locations
        self.make_label(wrap, self.tr("popular_locs"), size=13, weight="bold", fg=p["text"], bg=p["bg"]).pack(anchor=self.a_start, pady=(14, 8))
        loc_row = tk.Frame(wrap, bg=p["bg"])
        loc_row.pack(fill="x", pady=(0, 12))
        all_public = [prop for prop, _ in best]
        for c in CITIES:
            cnt = sum(1 for pr in all_public if pr.city == c)
            c_card = self.make_card(loc_row, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=14)
            c_card.pack(side=self.s_start, fill="x", expand=True, padx=5)
            self.make_label(c_card, localize_city(c, self.lang), size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
            self.make_label(c_card, f"{cnt} {self.tr('active_listings_lbl')}", size=9, fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start, pady=(2, 10))
            self.make_button(
                c_card,
                self.tr("explore"),
                lambda city_name=c: (self.filter_vars.update({"city": city_name}), self.navigate("find_home")),
                variant="secondary",
                padx=12,
                pady=5,
                font_size=9,
                radius=10,
            ).pack(anchor=self.a_start)

    def _render_property_section(self, parent: tk.Widget, title: str, items: List[Tuple[Property, MatchBreakdown]]) -> None:
        p = self.palette
        hdr = tk.Frame(parent, bg=p["bg"])
        hdr.pack(fill="x", pady=(12, 8))
        self.make_label(hdr, title, size=13, weight="bold", fg=p["text"], bg=p["bg"]).pack(side=self.s_start)
        va_txt = f"← {self.tr('view_all')}" if self.is_rtl else f"{self.tr('view_all')} →"
        self.make_button(hdr, va_txt, lambda: self.navigate("find_home"), variant="ghost", font_size=9).pack(side=self.s_end)

        row = tk.Frame(parent, bg=p["bg"])
        row.pack(fill="x", pady=(0, 10))
        for idx in range(3):
            row.grid_columnconfigure(idx, weight=1)
        for idx, (prop, brk) in enumerate(items):
            col = (2 - idx) if self.is_rtl else idx
            c = self._render_property_card(row, prop, brk, list_mode=False)
            c.grid(row=0, column=col, sticky="nsew", padx=5)

    # ------------------------------------------------------------------
    # SCREEN 5 — FIND A HOME (FILTER SIDEBAR MIRRORED IN RTL)
    # ------------------------------------------------------------------
    def _render_find_home(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        prefs = self.service.get_preferences(user.id) if user and user.role == "tenant" else None

        layout = tk.Frame(parent, bg=p["bg"], padx=20, pady=18)
        layout.pack(fill="both", expand=True)

        filt_col = 1 if self.is_rtl else 0
        res_col = 0 if self.is_rtl else 1
        layout.grid_columnconfigure(filt_col, weight=0)
        layout.grid_columnconfigure(res_col, weight=1)

        # Filter Panel
        f_panel = self.make_card(layout, padx=16, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
        f_panel.grid(row=0, column=filt_col, sticky="nw", padx=(16 if self.is_rtl else 0, 0 if self.is_rtl else 16))

        self.make_label(f_panel, self.tr("filters"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 10))

        search_v = tk.StringVar(value=self.filter_vars["search"])
        city_v = tk.StringVar(value=self.filter_vars["city"])
        neigh_v = tk.StringVar(value=self.filter_vars["neighborhood"])
        min_r_v = tk.StringVar(value=self.filter_vars["min_rent"])
        max_r_v = tk.StringVar(value=self.filter_vars["max_rent"])
        ptype_v = tk.StringVar(value=self.filter_vars["property_type"])
        bed_v = tk.StringVar(value=self.filter_vars["bedrooms"])
        bath_v = tk.StringVar(value=self.filter_vars["bathrooms"])
        furn_v = tk.StringVar(value=self.filter_vars["furnishing"])
        ver_v = tk.BooleanVar(value=self.filter_vars["verified_only"])
        avail_v = tk.BooleanVar(value=self.filter_vars["available_only"])
        dist_v = tk.StringVar(value=self.filter_vars["distance_preference"])
        dur_v = tk.StringVar(value=self.filter_vars["stay_duration"])
        sort_v = tk.StringVar(value=self.filter_vars["sort_by"])
        fac_vars = {f: tk.BooleanVar(value=(f in self.filter_vars["facilities"])) for f in FACILITIES_LIST[:8]}

        def lbl(txt_str: str) -> None:
            self.make_label(f_panel, txt_str, size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(7, 2))

        lbl(self.tr("keyword_loc"))
        self.make_entry(f_panel, textvariable=search_v, width=24).pack(fill="x", ipady=5)

        lbl(self.tr("city"))
        city_cb = ttk.Combobox(f_panel, textvariable=city_v, values=["All"] + CITIES, state="readonly", width=22)
        city_cb.pack(fill="x")

        lbl(self.tr("neighborhood"))
        all_neigh = ["All"] + (NEIGHBORHOODS_BY_CITY.get(city_v.get(), []) if city_v.get() != "All" else sorted({n for ns in NEIGHBORHOODS_BY_CITY.values() for n in ns}))
        neigh_cb = ttk.Combobox(f_panel, textvariable=neigh_v, values=all_neigh, state="readonly", width=22)
        neigh_cb.pack(fill="x")
        city_cb.bind("<<ComboboxSelected>>", lambda _e: (neigh_v.set("All"), neigh_cb.configure(values=["All"] + NEIGHBORHOODS_BY_CITY.get(city_v.get(), []))))

        lbl(self.tr("rent_range"))
        rent_row = tk.Frame(f_panel, bg=p["surface"])
        rent_row.pack(fill="x")
        self.make_entry(rent_row, textvariable=min_r_v, width=10).pack(side=self.s_start, ipady=4, padx=3)
        self.make_entry(rent_row, textvariable=max_r_v, width=10).pack(side=self.s_start, ipady=4, padx=3)

        lbl(self.tr("prop_type"))
        ttk.Combobox(f_panel, textvariable=ptype_v, values=["All"] + PROPERTY_TYPES, state="readonly", width=22).pack(fill="x")

        lbl(self.tr("min_bb"))
        bb_row = tk.Frame(f_panel, bg=p["surface"])
        bb_row.pack(fill="x")
        ttk.Combobox(bb_row, textvariable=bed_v, values=["0", "1", "2", "3"], state="readonly", width=8).pack(side=self.s_start, padx=3)
        ttk.Combobox(bb_row, textvariable=bath_v, values=["0", "1", "2"], state="readonly", width=8).pack(side=self.s_start, padx=3)

        lbl(self.tr("furnishing"))
        ttk.Combobox(f_panel, textvariable=furn_v, values=["All", "furnished", "unfurnished"], state="readonly", width=22).pack(fill="x")

        lbl(self.tr("dist_pref"))
        ttk.Combobox(f_panel, textvariable=dist_v, values=DISTANCE_PREFERENCES, state="readonly", width=22).pack(fill="x")

        lbl(self.tr("stay_dur"))
        ttk.Combobox(f_panel, textvariable=dur_v, values=["Any"] + STAY_DURATIONS, state="readonly", width=22).pack(fill="x")

        tk.Checkbutton(f_panel, text=self.txt(self.tr("verified_only")), variable=ver_v, bg=p["surface"], fg=p["text"], selectcolor=p["surface"], font=self._font(9, "normal", self.tr("verified_only"))).pack(anchor=self.a_start, pady=(8, 2))
        tk.Checkbutton(f_panel, text=self.txt(self.tr("available_only")), variable=avail_v, bg=p["surface"], fg=p["text"], selectcolor=p["surface"], font=self._font(9, "normal", self.tr("available_only"))).pack(anchor=self.a_start, pady=(0, 6))

        lbl(self.tr("facilities"))
        for fac in FACILITIES_LIST[:8]:
            tk.Checkbutton(f_panel, text=fac, variable=fac_vars[fac], bg=p["surface"], fg=p["text_sec"], selectcolor=p["surface"], font=self._font(8)).pack(anchor=self.a_start)

        def apply_filters() -> None:
            self.filter_vars.update(
                {
                    "search": search_v.get(),
                    "city": city_v.get(),
                    "neighborhood": neigh_v.get(),
                    "min_rent": min_r_v.get(),
                    "max_rent": max_r_v.get(),
                    "property_type": ptype_v.get(),
                    "bedrooms": bed_v.get(),
                    "bathrooms": bath_v.get(),
                    "furnishing": furn_v.get(),
                    "verified_only": ver_v.get(),
                    "available_only": avail_v.get(),
                    "facilities": [k for k, v in fac_vars.items() if v.get()],
                    "distance_preference": dist_v.get(),
                    "stay_duration": dur_v.get(),
                    "sort_by": sort_v.get(),
                }
            )
            self.render()

        def clear_filters() -> None:
            self.filter_vars.update(
                {
                    "search": "",
                    "city": "All",
                    "neighborhood": "All",
                    "min_rent": "",
                    "max_rent": "",
                    "property_type": "All",
                    "bedrooms": "0",
                    "bathrooms": "0",
                    "furnishing": "All",
                    "verified_only": False,
                    "available_only": False,
                    "facilities": [],
                    "distance_preference": "Any",
                    "stay_duration": "Any",
                    "sort_by": "best_match",
                }
            )
            self.render()

        btn_row = tk.Frame(f_panel, bg=p["surface"])
        btn_row.pack(fill="x", pady=(12, 0))
        self.make_button(btn_row, self.tr("apply"), apply_filters, variant="primary", padx=12, pady=6, radius=10).pack(side=self.s_start, expand=True, fill="x", padx=3)
        self.make_button(btn_row, self.tr("clear_filters"), clear_filters, variant="secondary", padx=10, pady=6, radius=10).pack(side=self.s_start, padx=3)

        # Results Area
        right = tk.Frame(layout, bg=p["bg"])
        right.grid(row=0, column=res_col, sticky="nsew")

        results = self.service.discover_properties(prefs, self.filter_vars)

        toolbar = self.make_card(right, padx=16, pady=10, bg=p["surface"], outer_bg=p["bg"], radius=14)
        toolbar.pack(fill="x", pady=(0, 12))
        self.make_label(toolbar, f"{len(results)} {self.tr('props_found')}", size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)

        tb_right = tk.Frame(toolbar, bg=p["surface"])
        tb_right.pack(side=self.s_end)

        sort_cb = ttk.Combobox(tb_right, textvariable=sort_v, values=["best_match", "lowest_price", "highest_price", "recently_added"], state="readonly", width=16)
        sort_cb.pack(side=self.s_start, padx=4)
        sort_cb.bind("<<ComboboxSelected>>", lambda _e: apply_filters())

        self.make_button(
            tb_right,
            self.tr("list_view") if self.view_mode == "grid" else self.tr("grid_view"),
            lambda: (setattr(self, "view_mode", "list" if self.view_mode == "grid" else "grid"), self.render()),
            variant="secondary",
            padx=10,
            pady=5,
            font_size=9,
            radius=10,
        ).pack(side=self.s_start, padx=4)

        if not results:
            empty = self.make_card(right, padx=32, pady=36, bg=p["surface"], outer_bg=p["bg"], radius=16)
            empty.pack(fill="x", pady=12)
            self.make_label(empty, self.tr("no_props_match"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack()
            self.make_label(empty, self.tr("try_clear"), size=10, fg=p["text_sec"], bg=p["surface"]).pack(pady=(4, 14))
            self.make_button(empty, self.tr("clear_filters"), clear_filters, variant="primary").pack()
            return

        grid_box = tk.Frame(right, bg=p["bg"])
        grid_box.pack(fill="both", expand=True)
        if self.view_mode == "list":
            for prop, brk in results:
                c = self._render_property_card(grid_box, prop, brk, list_mode=True)
                c.pack(fill="x", pady=(0, 12))
        else:
            grid_box.grid_columnconfigure(0, weight=1)
            grid_box.grid_columnconfigure(1, weight=1)
            for idx, (prop, brk) in enumerate(results):
                col = (1 - (idx % 2)) if self.is_rtl else (idx % 2)
                c = self._render_property_card(grid_box, prop, brk, list_mode=False)
                c.grid(row=idx // 2, column=col, sticky="nsew", padx=6, pady=(0, 12))

    # ------------------------------------------------------------------
    # SCREEN 6 — PROPERTY DETAILS
    # ------------------------------------------------------------------
    def _render_property_details(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None
        prop = self.service.get_property(self.selected_property_id or 0)
        if not prop:
            self.make_label(parent, "Property not found.", size=13, weight="bold", bg=p["bg"]).pack(pady=30)
            return

        prefs = self.service.get_preferences(user.id) if user.role == "tenant" else None
        breakdown = MatchScorer.calculate(prop, prefs)
        is_fav = prop.id in self.service.get_favorite_ids(user.id)
        is_cmp = prop.id in self.compare_ids

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=18)
        wrap.pack(fill="both", expand=True)

        back_target = "host_manage_properties" if user.role == "host" else ("admin_properties" if user.role == "admin" else "find_home")
        back_lbl = f"{self.tr('back')} →" if self.is_rtl else f"← {self.tr('back')}"
        self.make_button(wrap, back_lbl, lambda: self.navigate(back_target), variant="secondary", radius=10).pack(anchor=self.a_start, pady=(0, 12))

        cols = tk.Frame(wrap, bg=p["bg"])
        cols.pack(fill="both", expand=True)
        main_col = 1 if self.is_rtl else 0
        side_col = 0 if self.is_rtl else 1
        cols.grid_columnconfigure(main_col, weight=6)
        cols.grid_columnconfigure(side_col, weight=4)

        left = tk.Frame(cols, bg=p["bg"])
        left.grid(row=0, column=main_col, sticky="nsew", padx=(16 if self.is_rtl else 0, 0 if self.is_rtl else 16))

        gal_card = self.make_card(left, padx=16, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
        gal_card.pack(fill="x", pady=(0, 14))

        gal_idx = tk.IntVar(value=0)
        gal_holder = tk.Frame(gal_card, bg=p["surface"])
        gal_holder.pack(fill="x")

        def render_gallery_slot() -> None:
            self._clear_container(gal_holder)
            imgs = prop.images
            sel_path = imgs[gal_idx.get()].image_path if imgs and gal_idx.get() < len(imgs) else None
            vis = self.render_property_visual(gal_holder, prop, width=560, height=300, override_path=sel_path)
            vis.pack(fill="x")
            if len(imgs) > 1:
                nav = tk.Frame(gal_holder, bg=p["surface"], pady=6)
                nav.pack(fill="x")
                self.make_button(nav, "← Prev", lambda: (gal_idx.set((gal_idx.get() - 1) % len(imgs)), render_gallery_slot()), variant="secondary", padx=8, pady=4, font_size=9).pack(side=self.s_start)
                self.make_label(nav, f"Photo {gal_idx.get() + 1} of {len(imgs)}", size=9, fg=p["text_sec"], bg=p["surface"]).pack(side=self.s_start, padx=12)
                self.make_button(nav, "Next →", lambda: (gal_idx.set((gal_idx.get() + 1) % len(imgs)), render_gallery_slot()), variant="secondary", padx=8, pady=4, font_size=9).pack(side=self.s_start)

        render_gallery_slot()

        info_card = self.make_card(left, padx=20, pady=18, bg=p["surface"], outer_bg=p["bg"], radius=16)
        info_card.pack(fill="x", pady=(0, 14))

        self.make_label(info_card, prop.display_title(self.lang), size=16, weight="bold", fg=p["text"], bg=p["surface"], wraplength=560).pack(anchor=self.a_start)
        self.make_label(info_card, f"{prop.address} ({prop.neighborhood}, {localize_city(prop.city, self.lang)})", size=10, fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start, pady=(3, 8))
        self.make_label(info_card, f"{prop.monthly_rent:,} {self.tr('egp_month')}", size=16, weight="bold", fg=p["primary"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 12))

        # Three separate indicator boxes
        sep_row = tk.Frame(info_card, bg=p["surface"])
        sep_row.pack(fill="x", pady=(0, 14))
        for title_s, val_s, bg_s, fg_s in [
            (self.tr("match_score_lbl"), f"{breakdown.total}%", p["surface_muted"], p["primary"]),
            (self.tr("verification_lbl"), self.tr(prop.verification_status), p["success_bg"] if prop.verification_status == "verified" else p["warning_bg"], p["success"] if prop.verification_status == "verified" else p["warning"]),
            (self.tr("availability_lbl"), self.tr(prop.availability_status), p["success_bg"] if prop.availability_status == "available" else p["danger_bg"], p["success"] if prop.availability_status == "available" else p["danger"]),
        ]:
            bx = self.make_card(sep_row, padx=12, pady=10, bg=bg_s, outer_bg=p["surface"], radius=12)
            bx.pack(side=self.s_start, expand=True, fill="x", padx=4)
            self.make_label(bx, title_s, size=8, weight="bold", fg=p["text_sec"], bg=bg_s).pack(anchor=self.a_start)
            self.make_label(bx, val_s, size=11, weight="bold", fg=fg_s, bg=bg_s).pack(anchor=self.a_start)

        self.make_label(info_card, prop.display_description(self.lang), size=10, fg=p["text"], bg=p["surface"], wraplength=560).pack(anchor=self.a_start, pady=(4, 14))

        specs = [
            (self.tr("prop_type"), localize_type(prop.property_type, self.lang)),
            (f"{self.tr('bedrooms')} / {self.tr('bathrooms')} / {self.tr('beds')}", f"{prop.bedrooms} / {prop.bathrooms} / {prop.beds}"),
            (self.tr("furnishing"), self.tr(prop.furnishing)),
            ("Available From" if not self.is_rtl else "متاح اعتباراً من", prop.available_date),
            ("Security Deposit" if not self.is_rtl else "مبلغ التأمين", f"{prop.deposit:,} {self.tr('egp')}"),
            ("Contract Type" if not self.is_rtl else "نوع العقد", prop.contract_type),
            ("Utilities" if not self.is_rtl else "المرافق والفواتير", prop.utilities),
            ("Distance Note" if not self.is_rtl else "المسافة", prop.distance_note or "—"),
        ]
        spec_grid = self.make_card(info_card, padx=14, pady=12, bg=p["surface_muted"], outer_bg=p["surface"], radius=12)
        spec_grid.pack(fill="x", pady=(0, 12))
        k_col = 1 if self.is_rtl else 0
        v_col = 0 if self.is_rtl else 1
        spec_grid.grid_columnconfigure(v_col, weight=1)
        for idx, (k, v) in enumerate(specs):
            self.make_label(spec_grid, k, size=9, weight="bold", fg=p["text_sec"], bg=p["surface_muted"]).grid(row=idx, column=k_col, sticky=self.a_start, pady=3, padx=8)
            self.make_label(spec_grid, v, size=9, fg=p["text"], bg=p["surface_muted"], wraplength=360).grid(row=idx, column=v_col, sticky=self.a_start, pady=3)

        if prop.shared_details:
            sd = prop.shared_details
            self.make_label(
                info_card,
                f"Shared Details: {sd.get('availableBeds', 1)} available bed(s) · {sd.get('roomType', 'Double')} Room · Shared: {', '.join(sd.get('sharedFacilities', []))}",
                size=9,
                weight="bold",
                fg=p["primary"],
                bg=p["surface"],
                wraplength=540,
            ).pack(anchor=self.a_start, pady=(0, 8))

        if prop.host_family_details:
            hfd = prop.host_family_details
            self.make_label(
                info_card,
                f"Host Family: {hfd.get('privateRoomDetails', '')} | Meals: {'Included' if hfd.get('mealsIncluded') else 'Optional'} | Wi-Fi: {'Included' if hfd.get('wifiIncluded') else 'No'} | Rules: {hfd.get('familyRules', '')}",
                size=9,
                weight="bold",
                fg=p["primary"],
                bg=p["surface"],
                wraplength=540,
            ).pack(anchor=self.a_start, pady=(0, 8))

        self.make_label(info_card, f"{self.tr('facilities')}: " + (" · ".join(prop.facilities) or "—"), size=9, fg=p["text"], bg=p["surface"], wraplength=560).pack(anchor=self.a_start, pady=(4, 4))
        self.make_label(info_card, ("House Rules: " if not self.is_rtl else "قواعد السكن: ") + (" · ".join(prop.house_rules) or "—"), size=9, fg=p["text_sec"], bg=p["surface"], wraplength=560).pack(anchor=self.a_start)

        # Side Column
        right = tk.Frame(cols, bg=p["bg"])
        right.grid(row=0, column=side_col, sticky="nsew")

        m_card = self.make_card(right, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=16)
        m_card.pack(fill="x", pady=(0, 14))
        self.make_label(m_card, f"{self.tr('match_score_lbl')}: {breakdown.total}%", size=12, weight="bold", fg=p["primary"], bg=p["surface"]).pack(anchor=self.a_start)
        self.make_label(m_card, breakdown.summary_ar if self.lang == "ar" else breakdown.summary_en, size=9, fg=p["text_sec"], bg=p["surface"], wraplength=330).pack(anchor=self.a_start, pady=(3, 8))
        for fac in breakdown.factors:
            line = f"{fac.label_ar if self.lang == 'ar' else fac.label_en}: {fac.score:.0f}/{fac.max_score:.0f} — {fac.reason_ar if self.lang == 'ar' else fac.reason_en}"
            self.make_label(m_card, line, size=8, fg=p["text"], bg=p["surface"], wraplength=330).pack(anchor=self.a_start, pady=1)

        ai_exp_holder = tk.Frame(m_card, bg=p["surface"])
        ai_exp_holder.pack(fill="x")

        def explain_with_ai() -> None:
            self._clear_container(ai_exp_holder)
            used_ai, text = AiAssistantService.explain_match(prop, breakdown, self.lang)
            prefix = "[Gemini AI] " if used_ai else ""
            box = self.make_card(ai_exp_holder, padx=10, pady=8, bg=p["surface_muted"], outer_bg=p["surface"], radius=10)
            box.pack(fill="x", pady=(8, 0))
            self.make_label(box, prefix + text, size=9, fg=p["text"], bg=p["surface_muted"], wraplength=310).pack(anchor=self.a_start)

        self.make_button(m_card, self.tr("ai_explain_match"), explain_with_ai, variant="secondary", font_size=9, radius=10).pack(anchor=self.a_start, pady=(8, 0))

        if user.role == "tenant":
            act_card = self.make_card(right, padx=14, pady=12, bg=p["surface"], outer_bg=p["bg"], radius=14)
            act_card.pack(fill="x", pady=(0, 14))
            self.make_button(act_card, f"♥ {self.tr('favorited')}" if is_fav else f"♡ {self.tr('favorite')}", lambda: self._toggle_fav(prop.id), variant="secondary", radius=10).pack(side=self.s_start, expand=True, fill="x", padx=3)
            self.make_button(act_card, f"✓ {self.tr('compared')}" if is_cmp else self.tr("compare"), lambda: self._toggle_compare(prop.id), variant="secondary", radius=10).pack(side=self.s_start, expand=True, fill="x", padx=3)

        h_card = self.make_card(right, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=14)
        h_card.pack(fill="x", pady=(0, 14))
        self.make_label(h_card, self.tr("host_info"), size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
        self.make_label(h_card, f"{prop.host_name} · {prop.host_phone}", size=10, weight="bold", fg=p["primary"], bg=p["surface"]).pack(anchor=self.a_start, pady=(3, 4))
        if prop.host_bio:
            self.make_label(h_card, prop.host_bio, size=9, fg=p["text_sec"], bg=p["surface"], wraplength=330).pack(anchor=self.a_start, pady=(0, 8))
        if user.role == "tenant":
            self.make_button(h_card, self.tr("contact_host"), lambda: self._open_contact_host_dialog(prop), variant="secondary", font_size=9, radius=10).pack(anchor=self.a_start)

        if user.role == "tenant":
            req_card = self.make_card(right, padx=16, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
            req_card.pack(fill="x")
            self.make_label(req_card, self.tr("request_rental"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 8))

            if prop.availability_status != "available":
                self.make_label(req_card, self.tr("unavail_banner"), size=9, weight="bold", fg=p["danger"], bg=p["danger_bg"], wraplength=320, padx=10, pady=8).pack(fill="x")
            else:
                move_v = tk.StringVar(value=prop.available_date)
                dur_v = tk.StringVar(value=STAY_DURATIONS[2])
                self.make_label(req_card, self.tr("move_in_date"), size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
                self.make_entry(req_card, textvariable=move_v).pack(fill="x", ipady=5, pady=(2, 8))

                self.make_label(req_card, self.tr("expected_dur"), size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
                ttk.Combobox(req_card, textvariable=dur_v, values=STAY_DURATIONS, state="readonly").pack(fill="x", pady=(2, 8))

                self.make_label(req_card, self.tr("msg_host"), size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
                msg_txt = tk.Text(req_card, height=3, bg=p["surface_muted"], fg=p["text"], relief="flat", highlightthickness=1, highlightbackground=p["border"], font=self._font(9))
                msg_txt.pack(fill="x", pady=(2, 10))

                def submit_req() -> None:
                    res = self.service.submit_rental_request(user, prop.id, move_v.get(), dur_v.get(), msg_txt.get("1.0", "end").strip())
                    self.show_toast(res.message, "success" if res.ok else "error")
                    if res.ok:
                        self.navigate("tenant_requests")

                self.make_button(req_card, self.tr("submit_req"), submit_req, variant="primary", pady=9, radius=10).pack(fill="x")

    def _open_contact_host_dialog(self, prop: Property) -> None:
        if not self.current_user:
            return
        p = self.palette
        dlg = tk.Toplevel(self)
        dlg.title(f"Contact {prop.host_name}")
        dlg.geometry("420x280")
        dlg.configure(bg=p["surface"])

        self.make_label(dlg, f"{self.tr('contact_host')}: {prop.host_name}", size=12, weight="bold", fg=p["text"], bg=p["surface"], padx=16, pady=12).pack(anchor=self.a_start)
        txt = tk.Text(dlg, height=6, bg=p["surface_muted"], fg=p["text"], font=self._font(10), relief="flat", highlightthickness=1, highlightbackground=p["border"])
        txt.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        def send() -> None:
            res = self.service.contact_host(self.current_user, prop.id, txt.get("1.0", "end"))
            self.show_toast(res.message, "success" if res.ok else "error")
            if res.ok:
                dlg.destroy()

        self.make_button(dlg, "Send" if self.lang == "en" else "إرسال", send, variant="primary").pack(padx=16, pady=(0, 14), anchor=self.a_end)

    # ------------------------------------------------------------------
    # SCREEN 7 — COMPARE PROPERTIES (2 TO 4)
    # ------------------------------------------------------------------
    def _render_compare_screen(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None
        prefs = self.service.get_preferences(user.id)

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        hdr = self.make_card(wrap, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=14)
        hdr.pack(fill="x", pady=(0, 14))
        self.make_label(hdr, f"{self.tr('nav_compare')} ({len(self.compare_ids)} / 4)", size=14, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)

        public_props = [pr for pr in self.service.list_all_properties() if pr.is_publicly_visible() and pr.id not in self.compare_ids]
        if public_props and len(self.compare_ids) < 4:
            picker_row = tk.Frame(hdr, bg=p["surface"])
            picker_row.pack(side=self.s_end)
            options = [f"#{pr.id} — {pr.title[:30]} ({pr.city})" for pr in public_props]
            pick_v = tk.StringVar(value=options[0])
            ttk.Combobox(picker_row, textvariable=pick_v, values=options, state="readonly", width=34).pack(side=self.s_start, padx=4)

            def add_selected() -> None:
                pid = int(pick_v.get().split("—")[0].replace("#", "").strip())
                self._toggle_compare(pid)

            self.make_button(picker_row, "+ Add" if self.lang == "en" else "+ إضافة", add_selected, variant="primary", padx=10, pady=5, font_size=9, radius=10).pack(side=self.s_start, padx=4)

        props = [self.service.get_property(pid) for pid in self.compare_ids]
        props = [pr for pr in props if pr is not None]

        if len(props) < 2:
            empty = self.make_card(wrap, padx=28, pady=32, bg=p["surface"], outer_bg=p["bg"], radius=16)
            empty.pack(fill="x")
            self.make_label(empty, self.tr("compare_empty"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack()
            self.make_label(empty, f"Selected: {len(props)}" if self.lang == "en" else f"المختار حالياً: {len(props)}", size=10, fg=p["text_sec"], bg=p["surface"]).pack(pady=(4, 12))
            self.make_button(empty, self.tr("nav_find"), lambda: self.navigate("find_home"), variant="primary").pack()
            return

        table = self.make_card(wrap, padx=16, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
        table.pack(fill="x")
        n_props = len(props)
        feat_col = n_props if self.is_rtl else 0
        table.grid_columnconfigure(feat_col, weight=1)
        for i in range(n_props):
            p_col = (n_props - 1 - i) if self.is_rtl else (i + 1)
            table.grid_columnconfigure(p_col, weight=2)

        scores = {pr.id: MatchScorer.calculate(pr, prefs).total for pr in props}
        min_rent = min(pr.monthly_rent for pr in props)
        max_score = max(scores.values())

        self.make_label(table, self.tr("feature"), size=10, weight="bold", fg=p["text_sec"], bg=p["surface_muted"], padx=10, pady=10).grid(row=0, column=feat_col, sticky="nsew", padx=2, pady=2)
        for c_idx, pr in enumerate(props):
            p_col = (n_props - 1 - c_idx) if self.is_rtl else (c_idx + 1)
            col_hdr = tk.Frame(table, bg=p["surface_muted"], padx=10, pady=10)
            col_hdr.grid(row=0, column=p_col, sticky="nsew", padx=2, pady=2)
            self.make_label(col_hdr, pr.display_title(self.lang), size=10, weight="bold", fg=p["text"], bg=p["surface_muted"], wraplength=190).pack(anchor=self.a_start)
            btn_r = tk.Frame(col_hdr, bg=p["surface_muted"])
            btn_r.pack(anchor=self.a_start, pady=(6, 0))
            self.make_button(btn_r, self.tr("view_details"), lambda pid=pr.id: self.navigate("property_details", property_id=pid), variant="primary", padx=8, pady=3, font_size=8, radius=8).pack(side=self.s_start, padx=2)
            self.make_button(btn_r, self.tr("remove"), lambda pid=pr.id: self._toggle_compare(pid), variant="danger", padx=8, pady=3, font_size=8, radius=8).pack(side=self.s_start, padx=2)

        rows_spec = [
            (self.tr("egp_month"), lambda pr: f"{pr.monthly_rent:,} {self.tr('egp')}" + (" ★" if pr.monthly_rent == min_rent else "")),
            (self.tr("city"), lambda pr: f"{pr.neighborhood}, {localize_city(pr.city, self.lang)}"),
            (self.tr("prop_type"), lambda pr: localize_type(pr.property_type, self.lang)),
            (f"{self.tr('bedrooms')} / {self.tr('bathrooms')}", lambda pr: f"{pr.bedrooms} / {pr.bathrooms}"),
            (self.tr("furnishing"), lambda pr: self.tr(pr.furnishing)),
            (self.tr("facilities"), lambda pr: ", ".join(pr.facilities[:4]) + ("..." if len(pr.facilities) > 4 else "")),
            (self.tr("dist_pref"), lambda pr: pr.distance_note or "—"),
            (self.tr("verification_lbl"), lambda pr: self.tr(pr.verification_status)),
            (self.tr("availability_lbl"), lambda pr: self.tr(pr.availability_status)),
            (self.tr("match_score_lbl"), lambda pr: f"{scores[pr.id]}%" + (" ★" if scores[pr.id] == max_score else "")),
        ]

        for r_idx, (label, fn) in enumerate(rows_spec, start=1):
            self.make_label(table, label, size=9, weight="bold", fg=p["text_sec"], bg=p["surface"], padx=10, pady=8).grid(row=r_idx, column=feat_col, sticky="nsew", padx=2, pady=2)
            for c_idx, pr in enumerate(props):
                p_col = (n_props - 1 - c_idx) if self.is_rtl else (c_idx + 1)
                self.make_label(table, fn(pr), size=9, fg=p["text"], bg=p["surface"], padx=10, pady=8, wraplength=190).grid(row=r_idx, column=p_col, sticky="nsew", padx=2, pady=2)

    # ------------------------------------------------------------------
    # SCREEN 8 — FAVORITES
    # ------------------------------------------------------------------
    def _render_favorites_screen(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None
        prefs = self.service.get_preferences(user.id)

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        fav_ids = self.service.get_favorite_ids(user.id)
        fav_props = [self.service.get_property(pid) for pid in fav_ids]
        fav_props = [pr for pr in fav_props if pr is not None]

        q_var = tk.StringVar()
        top = self.make_card(wrap, padx=16, pady=12, bg=p["surface"], outer_bg=p["bg"], radius=14)
        top.pack(fill="x", pady=(0, 14))
        self.make_label(top, f"{self.tr('nav_favorites')} ({len(fav_props)})", size=13, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)

        list_holder = tk.Frame(wrap, bg=p["bg"])
        list_holder.pack(fill="both", expand=True)

        def draw_favs() -> None:
            self._clear_container(list_holder)
            term = q_var.get().strip().lower()
            shown = [pr for pr in fav_props if not term or term in f"{pr.title} {pr.title_ar} {pr.city} {pr.neighborhood}".lower()]
            if not shown:
                empty = self.make_card(list_holder, padx=28, pady=36, bg=p["surface"], outer_bg=p["bg"], radius=16)
                empty.pack(fill="x")
                self.make_label(empty, self.tr("no_favs"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack()
                self.make_button(empty, self.tr("nav_find"), lambda: self.navigate("find_home"), variant="primary").pack(pady=(12, 0))
                return

            list_holder.grid_columnconfigure(0, weight=1)
            list_holder.grid_columnconfigure(1, weight=1)
            for idx, pr in enumerate(shown):
                col = (1 - (idx % 2)) if self.is_rtl else (idx % 2)
                c = self._render_property_card(list_holder, pr, MatchScorer.calculate(pr, prefs))
                c.grid(row=idx // 2, column=col, sticky="nsew", padx=6, pady=(0, 12))

        if fav_props:
            s_entry = self.make_entry(top, textvariable=q_var, width=28)
            s_entry.pack(side=self.s_end, ipady=5)
            s_entry.bind("<KeyRelease>", lambda _e: draw_favs())
            self.make_label(top, self.tr("filter_saved"), size=9, fg=p["text_sec"], bg=p["surface"]).pack(side=self.s_end, padx=8)

        draw_favs()

    # ------------------------------------------------------------------
    # SCREEN 9 — TENANT RENTAL REQUESTS
    # ------------------------------------------------------------------
    def _render_tenant_requests(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        reqs = self.service.list_requests_for_tenant(user.id)
        filter_st = tk.StringVar(value="all")

        bar = self.make_card(wrap, padx=14, pady=10, bg=p["surface"], outer_bg=p["bg"], radius=14)
        bar.pack(fill="x", pady=(0, 14))
        holder = tk.Frame(wrap, bg=p["bg"])
        holder.pack(fill="both", expand=True)

        def draw() -> None:
            self._clear_container(holder)
            st = filter_st.get()
            shown = [r for r in reqs if st == "all" or r.status == st]
            if not shown:
                empty = self.make_card(holder, padx=24, pady=30, bg=p["surface"], outer_bg=p["bg"], radius=16)
                empty.pack(fill="x")
                self.make_label(empty, "No rental requests found." if self.lang == "en" else "لا توجد طلبات إيجار في هذه الفئة.", size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack()
                self.make_button(empty, self.tr("nav_find"), lambda: self.navigate("find_home"), variant="primary").pack(pady=(10, 0))
                return

            for r in shown:
                card = self.make_card(holder, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=14)
                card.pack(fill="x", pady=(0, 10))
                top_r = tk.Frame(card, bg=p["surface"])
                top_r.pack(fill="x")
                p_title = r.property_title_ar if self.lang == "ar" and r.property_title_ar else r.property_title
                self.make_label(top_r, p_title, size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)
                st_bg, st_fg = {
                    "pending": (p["warning_bg"], p["warning"]),
                    "accepted": (p["success_bg"], p["success"]),
                    "rejected": (p["danger_bg"], p["danger"]),
                    "cancelled": (p["neutral_bg"], p["text_sec"]),
                }.get(r.status, (p["neutral_bg"], p["text"]))
                self.make_chip(top_r, r.status.upper(), st_bg, st_fg).pack(side=self.s_end)

                self.make_label(
                    card,
                    f"{self.tr('host')}: {r.host_name} ({r.host_phone}) · {r.property_rent:,} {self.tr('egp_month')} · {r.move_in_date} · {r.stay_duration}",
                    size=9,
                    fg=p["text_sec"],
                    bg=p["surface"],
                ).pack(anchor=self.a_start, pady=(4, 6))
                if r.message:
                    self.make_label(card, f"\"{r.message}\"", size=9, fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 8))

                acts = tk.Frame(card, bg=p["surface"])
                acts.pack(anchor=self.a_start)
                self.make_button(acts, self.tr("view_prop"), lambda pid=r.property_id: self.navigate("property_details", property_id=pid), variant="secondary", padx=10, pady=4, font_size=9, radius=10).pack(side=self.s_start, padx=4)
                if r.status == "pending":
                    def cancel_req(rid: int = r.id) -> None:
                        if messagebox.askyesno(self.tr("cancel_req"), "Cancel this pending rental request?"):
                            res = self.service.cancel_rental_request(user, rid)
                            self.show_toast(res.message, "success" if res.ok else "error")
                            self.render()
                    self.make_button(acts, self.tr("cancel_req"), cancel_req, variant="danger", padx=10, pady=4, font_size=9, radius=10).pack(side=self.s_start, padx=4)

        for s in ["all", "pending", "accepted", "rejected", "cancelled"]:
            self.make_button(bar, s.title(), lambda sv=s: (filter_st.set(sv), draw()), variant="secondary", padx=10, pady=5, font_size=9, radius=10).pack(side=self.s_start, padx=3)

        draw()

    # ------------------------------------------------------------------
    # SCREEN 10 — PROFILE & SETTINGS
    # ------------------------------------------------------------------
    def _render_profile_settings(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        card = self.make_card(wrap, padx=20, pady=18, bg=p["surface"], outer_bg=p["bg"], radius=16)
        card.pack(fill="x", pady=(0, 14))
        self.make_label(card, self.tr("personal_info"), size=13, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 10))

        name_v = tk.StringVar(value=user.full_name)
        phone_v = tk.StringVar(value=user.phone)
        uni_v = tk.StringVar(value=user.university)
        work_v = tk.StringVar(value=user.workplace)
        nat_v = tk.StringVar(value=user.nationality)
        bio_v = tk.StringVar(value=user.bio)

        g = tk.Frame(card, bg=p["surface"])
        g.pack(fill="x")
        g.grid_columnconfigure(0, weight=1)
        g.grid_columnconfigure(1, weight=1)

        def pfield(r: int, c: int, label: str, var: tk.StringVar, readonly: bool = False) -> None:
            col = (1 - c) if self.is_rtl else c
            f = tk.Frame(g, bg=p["surface"])
            f.grid(row=r, column=col, sticky="ew", padx=6, pady=5)
            self.make_label(f, label, size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
            ent = self.make_entry(f, textvariable=var)
            if readonly:
                ent.configure(state="readonly")
            ent.pack(fill="x", ipady=5, pady=(2, 0))

        pfield(0, 0, self.tr("full_name"), name_v)
        pfield(0, 1, self.tr("email"), tk.StringVar(value=user.email), readonly=True)
        pfield(1, 0, self.tr("phone"), phone_v)
        pfield(1, 1, self.tr("account_role"), tk.StringVar(value=self.tr(user.role) + (f" ({self.tr(user.subtype)})" if user.subtype else "")), readonly=True)

        if user.subtype == "student":
            pfield(2, 0, self.tr("university"), uni_v)
        elif user.subtype == "worker":
            pfield(2, 0, self.tr("workplace"), work_v)
        elif user.subtype == "foreign_guest":
            pfield(2, 0, self.tr("nationality"), nat_v)
        pfield(2, 1, "Bio" if not self.is_rtl else "نبذة شخصية", bio_v)

        def save_prof() -> None:
            res = self.service.update_profile(
                user.id,
                {
                    "full_name": name_v.get(),
                    "phone": phone_v.get(),
                    "university": uni_v.get(),
                    "workplace": work_v.get(),
                    "nationality": nat_v.get(),
                    "bio": bio_v.get(),
                },
            )
            if res.ok:
                self.current_user = res.data
            self.show_toast(res.message, "success" if res.ok else "error")
            self.render()

        self.make_button(card, self.tr("save_profile"), save_prof, variant="primary", radius=10).pack(anchor=self.a_start, pady=(12, 0))

        if user.role == "tenant":
            prefs = self.service.get_preferences(user.id)
            pref_card = self.make_card(wrap, padx=20, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
            pref_card.pack(fill="x", pady=(0, 14))
            self.make_label(pref_card, self.tr("saved_prefs"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
            self.make_label(
                pref_card,
                f"{self.tr('city')}: {localize_city(prefs.preferred_city, self.lang) or self.tr('any')} · {prefs.min_budget:,}–{prefs.max_budget:,} {self.tr('egp')} · {self.tr(prefs.furnishing)}",
                size=10,
                fg=p["text_sec"],
                bg=p["surface"],
            ).pack(anchor=self.a_start, pady=(4, 10))
            self.make_button(pref_card, self.tr("edit_prefs"), lambda: self.navigate("tenant_onboarding"), variant="secondary", radius=10).pack(anchor=self.a_start)

        sec_card = self.make_card(wrap, padx=20, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
        sec_card.pack(fill="x")
        self.make_label(sec_card, self.tr("appearance_pw"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 10))

        tog_row = tk.Frame(sec_card, bg=p["surface"])
        tog_row.pack(fill="x", pady=(0, 12))
        self.make_button(tog_row, f"{self.tr('language')}: {self.tr('switch_lang_btn')}", self.toggle_language, variant="secondary", radius=10).pack(side=self.s_start, padx=4)
        self.make_button(tog_row, f"{self.tr('theme')}: {self.tr(self.theme_name)}", self.toggle_theme, variant="secondary", radius=10).pack(side=self.s_start, padx=4)
        self.make_button(tog_row, self.tr("reset_demo"), self._confirm_reset_demo, variant="secondary", radius=10).pack(side=self.s_start, padx=4)
        self.make_button(tog_row, self.tr("logout"), self._logout, variant="danger", radius=10).pack(side=self.s_end)

        cur_pw = tk.StringVar()
        new_pw = tk.StringVar()
        cfm_pw = tk.StringVar()
        pw_row = tk.Frame(sec_card, bg=p["surface"])
        pw_row.pack(fill="x", pady=(6, 0))
        for lbl_t, var in [("Current Password", cur_pw), ("New Password", new_pw), ("Confirm New", cfm_pw)]:
            bx = tk.Frame(pw_row, bg=p["surface"])
            bx.pack(side=self.s_start, expand=True, fill="x", padx=4)
            self.make_label(bx, lbl_t, size=8, weight="bold", fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start)
            self.make_entry(bx, textvariable=var, show="•").pack(fill="x", ipady=4)

        def change_pw() -> None:
            res = self.service.change_password(user.id, cur_pw.get(), new_pw.get(), cfm_pw.get())
            self.show_toast(res.message, "success" if res.ok else "error")
            if res.ok:
                cur_pw.set("")
                new_pw.set("")
                cfm_pw.set("")

        self.make_button(sec_card, self.tr("update_pw"), change_pw, variant="primary", radius=10).pack(anchor=self.a_start, pady=(10, 0))

    # ------------------------------------------------------------------
    # SCREEN 11 — HOST DASHBOARD
    # ------------------------------------------------------------------
    def _render_host_dashboard(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        my_props = [pr for pr in self.service.list_all_properties() if pr.host_id == user.id]
        my_reqs = self.service.list_requests_for_host(user.id)

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        kpis = [
            (self.tr("total_props"), len(my_props), p["primary"]),
            (self.tr("active_listings"), sum(1 for pr in my_props if pr.publication_status == "published" and pr.availability_status == "available"), p["success"]),
            (self.tr("pending_reqs"), sum(1 for r in my_reqs if r.status == "pending"), p["warning"]),
            (self.tr("accepted_reqs"), sum(1 for r in my_reqs if r.status == "accepted"), p["success"]),
        ]
        kpi_row = tk.Frame(wrap, bg=p["bg"])
        kpi_row.pack(fill="x", pady=(0, 16))
        for title_k, val_k, col_k in kpis:
            c = self.make_card(kpi_row, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=14)
            c.pack(side=self.s_start, expand=True, fill="x", padx=5)
            self.make_label(c, title_k, size=9, weight="bold", fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start)
            self.make_label(c, str(val_k), size=20, weight="bold", fg=col_k, bg=p["surface"]).pack(anchor=self.a_start, pady=(4, 0))

        req_card = self.make_card(wrap, padx=18, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
        req_card.pack(fill="x", pady=(0, 14))
        hdr = tk.Frame(req_card, bg=p["surface"])
        hdr.pack(fill="x", pady=(0, 8))
        self.make_label(hdr, self.tr("recent_reqs"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)
        self.make_button(hdr, self.tr("manage_all_reqs"), lambda: self.navigate("host_requests"), variant="secondary", font_size=9, radius=10).pack(side=self.s_end)

        if not my_reqs:
            self.make_label(req_card, "No incoming requests yet.", size=10, fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start, pady=8)
        else:
            for r in my_reqs[:4]:
                row = self.make_card(req_card, padx=12, pady=8, bg=p["surface_muted"], outer_bg=p["surface"], radius=10)
                row.pack(fill="x", pady=4)
                self.make_label(row, f"{r.tenant_name} ({self.tr(r.tenant_subtype or 'tenant')}) → {r.property_title}", size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(side=self.s_start)
                self.make_label(row, f"{r.status.upper()} · {r.move_in_date}", size=9, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(side=self.s_end)

        prop_card = self.make_card(wrap, padx=18, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
        prop_card.pack(fill="x")
        phdr = tk.Frame(prop_card, bg=p["surface"])
        phdr.pack(fill="x", pady=(0, 8))
        self.make_label(phdr, self.tr("my_props_overview"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)
        self.make_button(phdr, f"+ {self.tr('nav_host_add')}", lambda: self.navigate("host_add_property"), variant="primary", font_size=9, radius=10).pack(side=self.s_end)

        for pr in my_props:
            req_cnt = sum(1 for r in my_reqs if r.property_id == pr.id)
            prow = self.make_card(prop_card, padx=12, pady=8, bg=p["surface_muted"], outer_bg=p["surface"], radius=10)
            prow.pack(fill="x", pady=4)
            self.make_label(prow, f"{pr.display_title(self.lang)} ({localize_city(pr.city, self.lang)}) — {pr.monthly_rent:,} {self.tr('egp')}", size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(side=self.s_start)
            self.make_label(prow, f"{self.tr(pr.verification_status)} · {self.tr(pr.publication_status)} · {self.tr(pr.availability_status)} · {req_cnt}", size=9, fg=p["text_sec"], bg=p["surface_muted"]).pack(side=self.s_end)

    # ------------------------------------------------------------------
    # SCREEN 12 — HOST ADD / EDIT PROPERTY
    # ------------------------------------------------------------------
    def _render_host_property_form(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        existing = self.service.get_property(self.editing_property_id) if self.editing_property_id else None

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        card = self.make_card(wrap, padx=22, pady=20, bg=p["surface"], outer_bg=p["bg"], radius=16)
        card.pack(fill="x")

        self.make_label(card, self.tr("edit_prop_title") if existing else self.tr("add_prop_title"), size=15, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
        self.make_label(
            card,
            "New published listings are placed under Pending Verification until approved by an Administrator."
            if not self.is_rtl
            else "تخضع الإعلانات المنشورة حديثاً للمراجعة والتوثيق من قِبل المسؤول.",
            size=9,
            fg=p["text_sec"],
            bg=p["surface"],
        ).pack(anchor=self.a_start, pady=(2, 14))

        title_v = tk.StringVar(value=existing.title if existing else "")
        title_ar_v = tk.StringVar(value=existing.title_ar if existing else "")
        ptype_v = tk.StringVar(value=existing.property_type if existing else PROPERTY_TYPES[0])
        city_v = tk.StringVar(value=existing.city if existing else "Benha")
        neigh_v = tk.StringVar(value=existing.neighborhood if existing else "Al-Ahram")
        addr_v = tk.StringVar(value=existing.address if existing else "")
        rent_v = tk.StringVar(value=str(existing.monthly_rent) if existing else "4000")
        dep_v = tk.StringVar(value=str(existing.deposit) if existing else "4000")
        util_v = tk.StringVar(value=existing.utilities if existing else "Water included; electricity by meter")
        contract_v = tk.StringVar(value=existing.contract_type if existing else "Academic Year or Annual Lease")
        bed_v = tk.StringVar(value=str(existing.bedrooms) if existing else "1")
        bath_v = tk.StringVar(value=str(existing.bathrooms) if existing else "1")
        beds_v = tk.StringVar(value=str(existing.beds) if existing else "1")
        furn_v = tk.StringVar(value=existing.furnishing if existing else "furnished")
        avail_date_v = tk.StringVar(value=existing.available_date if existing else "2026-09-01")
        dist_v = tk.StringVar(value=existing.distance_note if existing else "")

        sh_beds_v = tk.StringVar(value=str(existing.shared_details.get("availableBeds", 2)) if existing and existing.shared_details else "2")
        sh_room_v = tk.StringVar(value=existing.shared_details.get("roomType", "Double") if existing and existing.shared_details else "Double")
        sh_fac_v = tk.StringVar(value=", ".join(existing.shared_details.get("sharedFacilities", [])) if existing and existing.shared_details else "Shared Kitchen, Laundry Area")
        hf_room_v = tk.StringVar(value=existing.host_family_details.get("privateRoomDetails", "") if existing and existing.host_family_details else "")
        hf_meals_v = tk.BooleanVar(value=bool(existing.host_family_details.get("mealsIncluded", True)) if existing and existing.host_family_details else True)
        hf_wifi_v = tk.BooleanVar(value=bool(existing.host_family_details.get("wifiIncluded", True)) if existing and existing.host_family_details else True)
        hf_rules_v = tk.StringVar(value=existing.host_family_details.get("familyRules", "") if existing and existing.host_family_details else "")

        fac_vars = {f: tk.BooleanVar(value=(f in existing.facilities if existing else f in ("High-Speed Wi-Fi", "Air Conditioning"))) for f in FACILITIES_LIST}
        image_list: List[Dict[str, Any]] = (
            [{"image_path": im.image_path, "is_primary": im.is_primary, "caption": im.caption} for im in existing.images]
            if existing
            else []
        )

        grid = tk.Frame(card, bg=p["surface"])
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        def fbox(r: int, c: int, lbl_txt: str) -> tk.Frame:
            col = (1 - c) if self.is_rtl else c
            f = tk.Frame(grid, bg=p["surface"])
            f.grid(row=r, column=col, sticky="ew", padx=6, pady=5)
            self.make_label(f, lbl_txt, size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
            return f

        self.make_entry(fbox(0, 0, "Property Title (English) *"), textvariable=title_v).pack(fill="x", ipady=5, pady=2)
        self.make_entry(fbox(0, 1, "Property Title (Arabic, optional)"), textvariable=title_ar_v).pack(fill="x", ipady=5, pady=2)

        ptype_cb = ttk.Combobox(fbox(1, 0, self.tr("prop_type") + " *"), textvariable=ptype_v, values=PROPERTY_TYPES, state="readonly")
        ptype_cb.pack(fill="x", pady=2)
        city_cb = ttk.Combobox(fbox(1, 1, self.tr("city") + " *"), textvariable=city_v, values=CITIES, state="readonly")
        city_cb.pack(fill="x", pady=2)

        neigh_cb = ttk.Combobox(fbox(2, 0, self.tr("neighborhood") + " *"), textvariable=neigh_v, values=NEIGHBORHOODS_BY_CITY.get(city_v.get(), []))
        neigh_cb.pack(fill="x", pady=2)
        city_cb.bind("<<ComboboxSelected>>", lambda _e: neigh_cb.configure(values=NEIGHBORHOODS_BY_CITY.get(city_v.get(), [])))

        self.make_entry(fbox(2, 1, "Full Street Address *"), textvariable=addr_v).pack(fill="x", ipady=5, pady=2)
        self.make_entry(fbox(3, 0, "Monthly Rent (EGP) *"), textvariable=rent_v).pack(fill="x", ipady=5, pady=2)
        self.make_entry(fbox(3, 1, "Security Deposit (EGP)"), textvariable=dep_v).pack(fill="x", ipady=5, pady=2)
        self.make_entry(fbox(4, 0, "Utilities Included / Terms"), textvariable=util_v).pack(fill="x", ipady=5, pady=2)
        self.make_entry(fbox(4, 1, "Contract Type"), textvariable=contract_v).pack(fill="x", ipady=5, pady=2)

        nums_f = fbox(5, 0, f"{self.tr('bedrooms')} / {self.tr('bathrooms')} / {self.tr('beds')}")
        nr = tk.Frame(nums_f, bg=p["surface"])
        nr.pack(fill="x", pady=2)
        ttk.Combobox(nr, textvariable=bed_v, values=["1", "2", "3", "4", "5"], state="readonly", width=6).pack(side=self.s_start, padx=3)
        ttk.Combobox(nr, textvariable=bath_v, values=["1", "2", "3"], state="readonly", width=6).pack(side=self.s_start, padx=3)
        ttk.Combobox(nr, textvariable=beds_v, values=["1", "2", "3", "4", "5", "6"], state="readonly", width=6).pack(side=self.s_start, padx=3)

        ttk.Combobox(fbox(5, 1, self.tr("furnishing") + " *"), textvariable=furn_v, values=["furnished", "unfurnished"], state="readonly").pack(fill="x", pady=2)
        self.make_entry(fbox(6, 0, "Available Date (YYYY-MM-DD) *"), textvariable=avail_date_v).pack(fill="x", ipady=5, pady=2)
        self.make_entry(fbox(6, 1, "Distance to Campus / Transit"), textvariable=dist_v).pack(fill="x", ipady=5, pady=2)

        cond_box = self.make_card(card, padx=14, pady=12, bg=p["surface_muted"], outer_bg=p["surface"], radius=12)

        def refresh_prop_cond(*_args: Any) -> None:
            for w in cond_box.winfo_children():
                if w.winfo_manager() != "place":
                    w.destroy()
            pt = ptype_v.get()
            if pt == "Shared Accommodation":
                cond_box.pack(fill="x", pady=10)
                self.make_label(cond_box, "Shared Accommodation Details", size=10, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(anchor=self.a_start)
                self.make_label(cond_box, "Available Beds *", size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(4, 2))
                ttk.Combobox(cond_box, textvariable=sh_beds_v, values=["1", "2", "3", "4", "5"], state="readonly").pack(anchor=self.a_start)
                self.make_label(cond_box, "Room Type", size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(6, 2))
                ttk.Combobox(cond_box, textvariable=sh_room_v, values=["Single", "Double", "Triple"], state="readonly").pack(anchor=self.a_start)
                self.make_label(cond_box, "Shared Facilities (comma-separated)", size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(6, 2))
                self.make_entry(cond_box, textvariable=sh_fac_v).pack(fill="x", ipady=4)
            elif pt == "Host Family":
                cond_box.pack(fill="x", pady=10)
                self.make_label(cond_box, "Host Family Details", size=10, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(anchor=self.a_start)
                self.make_label(cond_box, "Private Room Details *", size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(4, 2))
                self.make_entry(cond_box, textvariable=hf_room_v).pack(fill="x", ipady=4)
                tk.Checkbutton(cond_box, text="Home-cooked meals available", variable=hf_meals_v, bg=p["surface_muted"], fg=p["text"], selectcolor=p["surface_muted"]).pack(anchor=self.a_start, pady=3)
                tk.Checkbutton(cond_box, text="Wi-Fi included", variable=hf_wifi_v, bg=p["surface_muted"], fg=p["text"], selectcolor=p["surface_muted"]).pack(anchor=self.a_start, pady=3)
                self.make_label(cond_box, "Family House Rules", size=9, weight="bold", fg=p["text"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=(4, 2))
                self.make_entry(cond_box, textvariable=hf_rules_v).pack(fill="x", ipady=4)
            else:
                cond_box.pack_forget()

        ptype_cb.bind("<<ComboboxSelected>>", refresh_prop_cond)
        refresh_prop_cond()

        self.make_label(card, "Description * (editable — use AI Generator or write your own)", size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(10, 3))
        desc_txt = tk.Text(card, height=4, bg=p["surface_muted"], fg=p["text"], font=self._font(10), relief="flat", highlightthickness=1, highlightbackground=p["border"])
        desc_txt.pack(fill="x", pady=(0, 6))
        if existing:
            desc_txt.insert("1.0", existing.description)

        ai_bar = tk.Frame(card, bg=p["surface"])
        ai_bar.pack(fill="x", pady=(0, 10))
        tips_box = tk.Frame(card, bg=p["surface"])
        tips_box.pack(fill="x")

        def collect_draft_snapshot() -> Dict[str, Any]:
            return {
                "title": title_v.get(),
                "title_ar": title_ar_v.get(),
                "property_type": ptype_v.get(),
                "city": city_v.get(),
                "neighborhood": neigh_v.get(),
                "address": addr_v.get(),
                "monthly_rent": rent_v.get(),
                "utilities": util_v.get(),
                "bedrooms": bed_v.get(),
                "bathrooms": bath_v.get(),
                "furnishing": furn_v.get(),
                "distance_note": dist_v.get(),
                "description": desc_txt.get("1.0", "end").strip(),
                "facilities": [k for k, v in fac_vars.items() if v.get()],
                "house_rules": [r.strip() for r in rules_txt.get("1.0", "end").splitlines() if r.strip()],
                "images": image_list,
            }

        def run_ai_desc() -> None:
            used_ai, text = AiAssistantService.generate_property_description(collect_draft_snapshot(), self.lang)
            desc_txt.delete("1.0", "end")
            desc_txt.insert("1.0", text)
            self.show_toast("Generated editable description" + (" (Gemini AI)" if used_ai else " (Smart Template)"), "success")

        def run_ai_tips() -> None:
            self._clear_container(tips_box)
            used_ai, tips = AiAssistantService.listing_suggestions(collect_draft_snapshot(), self.lang)
            box = self.make_card(tips_box, padx=12, pady=10, bg=p["warning_bg"], outer_bg=p["surface"], radius=12)
            box.pack(fill="x", pady=(0, 8))
            self.make_label(box, "AI Listing Suggestions" if used_ai else "Listing Improvement Checklist", size=9, weight="bold", fg=p["warning"], bg=p["warning_bg"]).pack(anchor=self.a_start)
            for tip in tips:
                self.make_label(box, f"• {tip}", size=9, fg=p["text"], bg=p["warning_bg"], wraplength=820).pack(anchor=self.a_start)

        self.make_button(ai_bar, self.tr("ai_generate_desc"), run_ai_desc, variant="secondary", font_size=9, radius=10).pack(side=self.s_start, padx=4)
        self.make_button(ai_bar, self.tr("ai_suggestions"), run_ai_tips, variant="secondary", font_size=9, radius=10).pack(side=self.s_start, padx=4)

        self.make_label(card, self.tr("facilities"), size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(8, 4))
        fac_grid = tk.Frame(card, bg=p["surface"])
        fac_grid.pack(fill="x", pady=(0, 8))
        for idx, fac in enumerate(FACILITIES_LIST):
            col = (3 - (idx % 4)) if self.is_rtl else (idx % 4)
            fac_grid.grid_columnconfigure(idx % 4, weight=1)
            tk.Checkbutton(fac_grid, text=fac, variable=fac_vars[fac], bg=p["surface"], fg=p["text"], selectcolor=p["surface"], font=self._font(9)).grid(row=idx // 4, column=col, sticky=self.a_start, padx=6)

        self.make_label(card, "House Rules (one per line)", size=9, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(6, 2))
        rules_txt = tk.Text(card, height=3, bg=p["surface_muted"], fg=p["text"], font=self._font(9), relief="flat", highlightthickness=1, highlightbackground=p["border"])
        rules_txt.pack(fill="x", pady=(0, 10))
        if existing and existing.house_rules:
            rules_txt.insert("1.0", "\n".join(existing.house_rules))
        elif not existing:
            rules_txt.insert("1.0", "No indoor smoking\nRespect quiet hours after 11:00 PM")

        self.make_label(card, "Property Images (Upload, Preview, Remove, Select Primary)", size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(6, 4))
        img_box = self.make_card(card, padx=12, pady=10, bg=p["surface_muted"], outer_bg=p["surface"], radius=12)
        img_box.pack(fill="x", pady=(0, 14))
        img_list_frame = tk.Frame(img_box, bg=p["surface_muted"])
        img_list_frame.pack(fill="x")

        def render_img_list() -> None:
            self._clear_container(img_list_frame)
            if not image_list:
                self.make_label(img_list_frame, "No photos uploaded yet (an architectural floorplan card will be used).", size=9, fg=p["text_sec"], bg=p["surface_muted"]).pack(anchor=self.a_start, pady=4)
                return
            for idx, im in enumerate(image_list):
                row = self.make_card(img_list_frame, padx=8, pady=6, bg=p["surface"], outer_bg=p["surface_muted"], radius=10)
                row.pack(fill="x", pady=3)
                photo = self.load_photo(im["image_path"], 64, 48, radius=8)
                if photo:
                    thumb = tk.Label(row, image=photo, bg=p["surface"])
                    thumb.image = photo
                    thumb.pack(side=self.s_start, padx=6)
                name = os.path.basename(im["image_path"])
                lbl_txt = f"{name}" + ("  [PRIMARY]" if im.get("is_primary") else "")
                self.make_label(row, lbl_txt, size=9, weight="bold" if im.get("is_primary") else "normal", fg=p["primary"] if im.get("is_primary") else p["text"], bg=p["surface"]).pack(side=self.s_start)

                def set_pri(i: int = idx) -> None:
                    for j, item in enumerate(image_list):
                        item["is_primary"] = (j == i)
                    render_img_list()

                def remove_im(i: int = idx) -> None:
                    was_pri = image_list[i].get("is_primary", False)
                    image_list.pop(i)
                    if was_pri and image_list:
                        image_list[0]["is_primary"] = True
                    render_img_list()

                self.make_button(row, self.tr("remove"), remove_im, variant="danger", padx=8, pady=3, font_size=8, radius=8).pack(side=self.s_end, padx=3)
                if not im.get("is_primary"):
                    self.make_button(row, "Set Primary", set_pri, variant="secondary", padx=8, pady=3, font_size=8, radius=8).pack(side=self.s_end, padx=3)

        def upload_photos() -> None:
            paths = filedialog.askopenfilenames(
                title="Select Property Images",
                filetypes=[("Image files", "*.png *.jpg *.jpeg *.webp *.gif"), ("All files", "*.*")],
            )
            for path_str in paths:
                image_list.append({"image_path": path_str, "is_primary": len(image_list) == 0, "caption": ""})
            render_img_list()

        self.make_button(img_box, "+ Upload Property Photos", upload_photos, variant="secondary", font_size=9, radius=10).pack(anchor=self.a_start, pady=(0, 6))
        render_img_list()

        btn_bar = tk.Frame(card, bg=p["surface"])
        btn_bar.pack(fill="x", pady=(6, 0))

        def save_listing(pub_status: str) -> None:
            try:
                rent_val = int(rent_v.get() or 0)
            except ValueError:
                rent_val = 0
            try:
                dep_val = int(dep_v.get() or 0)
            except ValueError:
                dep_val = 0

            shared_d = None
            if ptype_v.get() == "Shared Accommodation":
                shared_d = {
                    "availableBeds": int(sh_beds_v.get() or 1),
                    "roomType": sh_room_v.get(),
                    "sharedFacilities": [x.strip() for x in sh_fac_v.get().split(",") if x.strip()],
                }
            hf_d = None
            if ptype_v.get() == "Host Family":
                hf_d = {
                    "privateRoomDetails": hf_room_v.get(),
                    "mealsIncluded": hf_meals_v.get(),
                    "wifiIncluded": hf_wifi_v.get(),
                    "familyRules": hf_rules_v.get(),
                }

            payload = {
                "title": title_v.get().strip(),
                "title_ar": title_ar_v.get().strip(),
                "description": desc_txt.get("1.0", "end").strip(),
                "property_type": ptype_v.get(),
                "city": city_v.get(),
                "neighborhood": neigh_v.get().strip(),
                "address": addr_v.get().strip(),
                "monthly_rent": rent_val,
                "deposit": dep_val,
                "utilities": util_v.get().strip(),
                "contract_type": contract_v.get().strip(),
                "bedrooms": int(bed_v.get() or 1),
                "bathrooms": int(bath_v.get() or 1),
                "beds": int(beds_v.get() or 1),
                "furnishing": furn_v.get(),
                "available_date": avail_date_v.get().strip(),
                "distance_note": dist_v.get().strip(),
                "facilities": [k for k, v in fac_vars.items() if v.get()],
                "house_rules": [ln.strip() for ln in rules_txt.get("1.0", "end").splitlines() if ln.strip()],
                "shared_details": shared_d,
                "host_family_details": hf_d,
                "publication_status": pub_status,
            }
            res = self.service.save_property(user, payload, image_list, property_id=existing.id if existing else None)
            self.show_toast(res.message, "success" if res.ok else "error")
            if res.ok:
                self.navigate("host_manage_properties")

        self.make_button(btn_bar, self.tr("cancel"), lambda: self.navigate("host_manage_properties"), variant="ghost").pack(side=self.s_start)
        self.make_button(btn_bar, self.tr("publish_listing"), lambda: save_listing("published"), variant="primary", radius=10).pack(side=self.s_end, padx=4)
        self.make_button(btn_bar, self.tr("save_draft"), lambda: save_listing("draft"), variant="secondary", radius=10).pack(side=self.s_end, padx=4)

    # ------------------------------------------------------------------
    # SCREEN 13 — HOST MANAGE PROPERTIES
    # ------------------------------------------------------------------
    def _render_host_manage_properties(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        my_props = [pr for pr in self.service.list_all_properties() if pr.host_id == user.id]
        if not my_props:
            empty = self.make_card(wrap, padx=28, pady=34, bg=p["surface"], outer_bg=p["bg"], radius=16)
            empty.pack(fill="x")
            self.make_label(empty, "You haven't created any listings yet.", size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack()
            self.make_button(empty, f"+ {self.tr('nav_host_add')}", lambda: self.navigate("host_add_property"), variant="primary").pack(pady=(12, 0))
            return

        for pr in my_props:
            card = self.make_card(wrap, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=16)
            card.pack(fill="x", pady=(0, 10))
            vis = self.render_property_visual(card, pr, width=165, height=106)
            vis.pack(side=self.s_start, padx=10)

            info = tk.Frame(card, bg=p["surface"])
            info.pack(side=self.s_start, fill="both", expand=True)
            self.make_label(info, pr.display_title(self.lang), size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start)
            self.make_label(info, f"{pr.neighborhood}, {localize_city(pr.city, self.lang)} · {pr.monthly_rent:,} {self.tr('egp_month')} · {localize_type(pr.property_type, self.lang)}", size=9, fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start, pady=(2, 6))
            self.make_label(
                info,
                f"{self.tr(pr.publication_status)}  |  {self.tr(pr.verification_status)}  |  {self.tr(pr.availability_status)}",
                size=9,
                weight="bold",
                fg=p["primary"],
                bg=p["surface"],
            ).pack(anchor=self.a_start)
            if pr.verification_status == "rejected" and pr.rejection_reason:
                self.make_label(info, f"Admin Note: {pr.rejection_reason}", size=8, weight="bold", fg=p["danger"], bg=p["danger_bg"], padx=6, pady=2).pack(anchor=self.a_start, pady=(4, 0))

            acts = tk.Frame(card, bg=p["surface"])
            acts.pack(side=self.s_end, padx=8)
            self.make_button(acts, self.tr("view"), lambda pid=pr.id: self.navigate("property_details", property_id=pid), variant="secondary", padx=8, pady=4, font_size=9, radius=8).pack(fill="x", pady=2)
            self.make_button(acts, self.tr("edit"), lambda pid=pr.id: self.navigate("host_add_property", edit_id=pid), variant="secondary", padx=8, pady=4, font_size=9, radius=8).pack(fill="x", pady=2)
            self.make_button(
                acts,
                self.tr("mark_unavail") if pr.availability_status == "available" else self.tr("mark_avail"),
                lambda pid=pr.id: (self.show_toast(self.service.toggle_availability(user, pid).message, "info"), self.render()),
                variant="secondary",
                padx=8,
                pady=4,
                font_size=9,
                radius=8,
            ).pack(fill="x", pady=2)

            def confirm_del(pid: int = pr.id, title_s: str = pr.title) -> None:
                if messagebox.askyesno(self.tr("delete"), f"Permanently delete '{title_s}'?"):
                    res = self.service.delete_property(user, pid)
                    self.show_toast(res.message, "success" if res.ok else "error")
                    self.render()

            self.make_button(acts, self.tr("delete"), confirm_del, variant="danger", padx=8, pady=4, font_size=9, radius=8).pack(fill="x", pady=2)

    # ------------------------------------------------------------------
    # SCREEN 14 — HOST RENTAL REQUEST MANAGEMENT
    # ------------------------------------------------------------------
    def _render_host_requests(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        reqs = self.service.list_requests_for_host(user.id)
        if not reqs:
            empty = self.make_card(wrap, padx=28, pady=32, bg=p["surface"], outer_bg=p["bg"], radius=16)
            empty.pack(fill="x")
            self.make_label(empty, "No incoming rental requests yet.", size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack()
            return

        for r in reqs:
            card = self.make_card(wrap, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=14)
            card.pack(fill="x", pady=(0, 10))
            top = tk.Frame(card, bg=p["surface"])
            top.pack(fill="x")
            sub_detail = r.tenant_university or r.tenant_workplace or r.tenant_nationality or ""
            self.make_label(
                top,
                f"{r.tenant_name} ({self.tr(r.tenant_subtype or 'tenant')}{', ' + sub_detail if sub_detail else ''})",
                size=11,
                weight="bold",
                fg=p["text"],
                bg=p["surface"],
            ).pack(side=self.s_start)
            self.make_chip(top, r.status.upper(), p["surface_muted"], p["primary"]).pack(side=self.s_end)

            self.make_label(
                card,
                f"{r.property_title} ({self.tr(r.property_availability)}) · {r.move_in_date} · {r.stay_duration}",
                size=9,
                fg=p["text_sec"],
                bg=p["surface"],
            ).pack(anchor=self.a_start, pady=(4, 4))
            if r.message:
                self.make_label(card, f"\"{r.message}\"", size=9, fg=p["text"], bg=p["surface"], wraplength=800).pack(anchor=self.a_start, pady=(0, 8))

            acts = tk.Frame(card, bg=p["surface"])
            acts.pack(anchor=self.a_start)
            self.make_button(acts, self.tr("req_details"), lambda req=r: self._open_request_detail_modal(req), variant="secondary", padx=10, pady=4, font_size=9, radius=10).pack(side=self.s_start, padx=4)
            if r.status == "pending":
                def respond(rid: int = r.id, dec: str = "accepted") -> None:
                    res = self.service.respond_to_request(user, rid, dec)
                    self.show_toast(res.message, "success" if res.ok else "error")
                    self.render()

                self.make_button(acts, self.tr("accept_req"), lambda rid=r.id: respond(rid, "accepted"), variant="success", padx=10, pady=4, font_size=9, radius=10).pack(side=self.s_start, padx=4)
                self.make_button(acts, self.tr("reject"), lambda rid=r.id: respond(rid, "rejected"), variant="danger", padx=10, pady=4, font_size=9, radius=10).pack(side=self.s_start, padx=4)

    def _open_request_detail_modal(self, req: RentalRequest) -> None:
        p = self.palette
        dlg = tk.Toplevel(self)
        dlg.title("Rental Request Details")
        dlg.geometry("440x320")
        dlg.configure(bg=p["surface"], padx=18, pady=16)

        lines = [
            f"Property: {req.property_title}",
            f"Tenant: {req.tenant_name}",
            f"Email: {req.tenant_email}",
            f"Phone: {req.tenant_phone}",
            f"Subtype: {req.tenant_subtype or 'N/A'}",
            f"Move-in Date: {req.move_in_date}",
            f"Duration: {req.stay_duration}",
            f"Status: {req.status}",
            f"Message: {req.message or '—'}",
        ]
        for ln in lines:
            self.make_label(dlg, ln, size=10, fg=p["text"], bg=p["surface"], wraplength=390).pack(anchor=self.a_start, pady=2)

    # ------------------------------------------------------------------
    # SCREEN 15 — ADMIN DASHBOARD
    # ------------------------------------------------------------------
    def _render_admin_dashboard(self, parent: tk.Widget) -> None:
        p = self.palette
        stats = self.service.get_admin_stats()

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        kpis = [
            (self.tr("total_users"), stats["total_users"], p["text"]),
            (self.tr("tenants"), stats["total_tenants"], p["primary"]),
            (self.tr("hosts"), stats["total_hosts"], p["primary"]),
            (self.tr("total_props"), stats["total_properties"], p["text"]),
            (self.tr("pending_ver"), stats["pending_verifications"], p["warning"]),
            (self.tr("active_listings"), stats["active_listings"], p["success"]),
        ]
        kpi_row = tk.Frame(wrap, bg=p["bg"])
        kpi_row.pack(fill="x", pady=(0, 16))
        for title_k, val_k, col_k in kpis:
            c = self.make_card(kpi_row, padx=14, pady=12, bg=p["surface"], outer_bg=p["bg"], radius=14)
            c.pack(side=self.s_start, expand=True, fill="x", padx=4)
            self.make_label(c, title_k, size=8, weight="bold", fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start)
            self.make_label(c, str(val_k), size=18, weight="bold", fg=col_k, bg=p["surface"]).pack(anchor=self.a_start, pady=(3, 0))

        charts_row = tk.Frame(wrap, bg=p["bg"])
        charts_row.pack(fill="x", pady=(0, 16))
        charts_row.grid_columnconfigure(0, weight=1)
        charts_row.grid_columnconfigure(1, weight=1)

        c0 = 1 if self.is_rtl else 0
        c1 = 0 if self.is_rtl else 1

        city_chart_card = self.make_card(charts_row, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=16)
        city_chart_card.grid(row=0, column=c0, sticky="nsew", padx=5)
        self.make_label(city_chart_card, self.tr("props_by_city"), size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 8))
        self._draw_bar_chart(city_chart_card, [(localize_city(k, self.lang), v) for k, v in stats["by_city"].items()], p["primary"])

        ver_chart_card = self.make_card(charts_row, padx=16, pady=14, bg=p["surface"], outer_bg=p["bg"], radius=16)
        ver_chart_card.grid(row=0, column=c1, sticky="nsew", padx=5)
        self.make_label(ver_chart_card, self.tr("ver_overview"), size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 8))
        self._draw_bar_chart(
            ver_chart_card,
            [
                (self.tr("verified"), stats["verified_properties"]),
                (self.tr("pending"), stats["pending_verifications"]),
                (self.tr("rejected"), stats["rejected_properties"]),
                (self.tr("nav_requests"), stats["total_requests"]),
            ],
            p["success"],
        )

        act_card = self.make_card(wrap, padx=18, pady=16, bg=p["surface"], outer_bg=p["bg"], radius=16)
        act_card.pack(fill="x")
        self.make_label(act_card, self.tr("recent_activity"), size=12, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 8))
        for r in stats["recent_requests"]:
            row = self.make_card(act_card, padx=12, pady=8, bg=p["surface_muted"], outer_bg=p["surface"], radius=10)
            row.pack(fill="x", pady=3)
            self.make_label(row, f"{r.tenant_name} → '{r.property_title}' ({r.host_name})", size=9, fg=p["text"], bg=p["surface_muted"]).pack(side=self.s_start)
            self.make_label(row, f"{r.status.upper()} · {r.created_at}", size=8, weight="bold", fg=p["primary"], bg=p["surface_muted"]).pack(side=self.s_end)

    def _draw_bar_chart(self, parent: tk.Widget, items: List[Tuple[str, int]], bar_color: str) -> None:
        p = self.palette
        w, h = 420, 175
        canvas = tk.Canvas(parent, width=w, height=h, bg=p["surface"], highlightthickness=0)
        canvas.pack(fill="x")
        max_v = max([v for _, v in items] + [1])
        slot_w = w // max(1, len(items))
        for idx, (label, val) in enumerate(items):
            x0 = idx * slot_w + 22
            x1 = (idx + 1) * slot_w - 22
            bar_h = int((val / max_v) * 100)
            y1 = 135
            y0 = y1 - bar_h
            canvas.create_rectangle(x0, y0, x1, y1, fill=bar_color, outline="")
            canvas.create_text((x0 + x1) // 2, y0 - 10, text=str(val), fill=p["text"], font=self._font(9, "bold"))
            lbl_s = self.txt(label)
            canvas.create_text((x0 + x1) // 2, 152, text=lbl_s, fill=p["text_sec"], font=self._font(8, "normal", label))

    # ------------------------------------------------------------------
    # SCREEN 16 — ADMIN MANAGE USERS
    # ------------------------------------------------------------------
    def _render_admin_users(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        search_v = tk.StringVar()
        role_v = tk.StringVar(value="all")

        bar = self.make_card(wrap, padx=14, pady=12, bg=p["surface"], outer_bg=p["bg"], radius=14)
        bar.pack(fill="x", pady=(0, 12))
        s_ent = self.make_entry(bar, textvariable=search_v, width=28)
        s_ent.pack(side=self.s_start, ipady=5, padx=4)
        role_cb = ttk.Combobox(bar, textvariable=role_v, values=["all", "tenant", "host", "admin"], state="readonly", width=12)
        role_cb.pack(side=self.s_start, padx=4)

        list_box = tk.Frame(wrap, bg=p["bg"])
        list_box.pack(fill="both", expand=True)

        def draw_users() -> None:
            self._clear_container(list_box)
            users = self.service.admin_list_users(user, role=role_v.get(), search=search_v.get())
            for u in users:
                card = self.make_card(list_box, padx=14, pady=10, bg=p["surface"], outer_bg=p["bg"], radius=12)
                card.pack(fill="x", pady=4)
                self.make_label(card, f"#{u.id} · {u.full_name} ({u.email})", size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)
                self.make_label(card, f"  |  {self.tr(u.role)}{(' / ' + self.tr(u.subtype)) if u.subtype else ''} · {u.status.upper()} · {u.created_at}", size=9, fg=p["text_sec"], bg=p["surface"]).pack(side=self.s_start)

                acts = tk.Frame(card, bg=p["surface"])
                acts.pack(side=self.s_end)
                self.make_button(acts, self.tr("details_btn"), lambda target=u: self._open_user_detail_modal(target), variant="secondary", padx=8, pady=4, font_size=8, radius=8).pack(side=self.s_start, padx=3)
                if u.id != user.id:
                    def toggle_u(tid: int = u.id) -> None:
                        res = self.service.admin_toggle_user_status(user, tid)
                        self.show_toast(res.message, "success" if res.ok else "error")
                        draw_users()

                    self.make_button(
                        acts,
                        self.tr("deactivate") if u.status == "active" else self.tr("activate"),
                        toggle_u,
                        variant="danger" if u.status == "active" else "success",
                        padx=8,
                        pady=4,
                        font_size=8,
                        radius=8,
                    ).pack(side=self.s_start, padx=3)

        self.make_button(bar, self.tr("filter_btn"), draw_users, variant="primary", padx=12, pady=5, font_size=9, radius=10).pack(side=self.s_start, padx=4)
        s_ent.bind("<Return>", lambda _e: draw_users())
        role_cb.bind("<<ComboboxSelected>>", lambda _e: draw_users())
        draw_users()

    def _open_user_detail_modal(self, u: User) -> None:
        p = self.palette
        dlg = tk.Toplevel(self)
        dlg.title(f"User #{u.id} — {u.full_name}")
        dlg.geometry("420x300")
        dlg.configure(bg=p["surface"], padx=18, pady=16)
        for line in [
            f"ID: #{u.id}",
            f"Full Name: {u.full_name}",
            f"Email: {u.email}",
            f"Phone: {u.phone}",
            f"Role: {u.role} ({u.subtype or 'N/A'})",
            f"Status: {u.status}",
            f"University: {u.university or '—'}",
            f"Workplace: {u.workplace or '—'}",
            f"Nationality: {u.nationality or '—'}",
            f"Joined: {u.created_at}",
        ]:
            self.make_label(dlg, line, size=10, fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=2)

    # ------------------------------------------------------------------
    # SCREEN 17 — ADMIN PROPERTY MANAGEMENT & VERIFICATION
    # ------------------------------------------------------------------
    def _render_admin_properties(self, parent: tk.Widget) -> None:
        p = self.palette
        user = self.current_user
        assert user is not None

        wrap = tk.Frame(parent, bg=p["bg"], padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        filt_v = tk.StringVar(value="all")
        bar = self.make_card(wrap, padx=14, pady=10, bg=p["surface"], outer_bg=p["bg"], radius=14)
        bar.pack(fill="x", pady=(0, 12))
        holder = tk.Frame(wrap, bg=p["bg"])
        holder.pack(fill="both", expand=True)

        def draw_props() -> None:
            self._clear_container(holder)
            all_p = self.service.list_all_properties()
            f = filt_v.get()
            if f in ("pending", "verified", "rejected"):
                shown = [pr for pr in all_p if pr.verification_status == f]
            elif f in ("published", "unpublished"):
                shown = [pr for pr in all_p if pr.publication_status == f]
            else:
                shown = all_p

            if not shown:
                empty = self.make_card(holder, padx=24, pady=28, bg=p["surface"], outer_bg=p["bg"], radius=16)
                empty.pack(fill="x")
                self.make_label(empty, "No properties match this moderation filter.", size=11, weight="bold", fg=p["text"], bg=p["surface"]).pack()
                return

            for pr in shown:
                card = self.make_card(holder, padx=14, pady=12, bg=p["surface"], outer_bg=p["bg"], radius=14)
                card.pack(fill="x", pady=5)
                top = tk.Frame(card, bg=p["surface"])
                top.pack(fill="x")
                self.make_label(top, f"#{pr.id} · {pr.display_title(self.lang)} ({localize_city(pr.city, self.lang)})", size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(side=self.s_start)
                self.make_label(
                    top,
                    f"{self.tr(pr.verification_status)}  |  {self.tr(pr.publication_status)}  |  {self.tr(pr.availability_status)}",
                    size=8,
                    weight="bold",
                    fg=p["primary"],
                    bg=p["surface"],
                ).pack(side=self.s_end)

                self.make_label(card, f"{self.tr('host')}: {pr.host_name} · {pr.monthly_rent:,} {self.tr('egp_month')} · {localize_type(pr.property_type, self.lang)}", size=9, fg=p["text_sec"], bg=p["surface"]).pack(anchor=self.a_start, pady=(3, 6))
                if pr.rejection_reason:
                    self.make_label(card, f"Rejection Reason: {pr.rejection_reason}", size=8, weight="bold", fg=p["danger"], bg=p["danger_bg"], padx=6, pady=2).pack(anchor=self.a_start, pady=(0, 6))

                acts = tk.Frame(card, bg=p["surface"])
                acts.pack(anchor=self.a_start)
                self.make_button(acts, self.tr("inspect_details"), lambda pid=pr.id: self.navigate("property_details", property_id=pid), variant="secondary", padx=8, pady=4, font_size=8, radius=8).pack(side=self.s_start, padx=3)
                if pr.verification_status != "verified":
                    self.make_button(
                        acts,
                        self.tr("approve_ver"),
                        lambda pid=pr.id: (self.show_toast(self.service.admin_verify_property(user, pid, "verified").message, "success"), draw_props()),
                        variant="success",
                        padx=8,
                        pady=4,
                        font_size=8,
                        radius=8,
                    ).pack(side=self.s_start, padx=3)
                if pr.verification_status != "rejected":
                    self.make_button(
                        acts,
                        self.tr("reject_ver"),
                        lambda pid=pr.id: self._open_reject_reason_dialog(pid, draw_props),
                        variant="danger",
                        padx=8,
                        pady=4,
                        font_size=8,
                        radius=8,
                    ).pack(side=self.s_start, padx=3)
                self.make_button(
                    acts,
                    self.tr("deactivate_pub") if pr.publication_status == "published" else self.tr("activate_pub"),
                    lambda pid=pr.id: (self.show_toast(self.service.admin_toggle_publication(user, pid).message, "info"), draw_props()),
                    variant="secondary",
                    padx=8,
                    pady=4,
                    font_size=8,
                    radius=8,
                ).pack(side=self.s_start, padx=3)

        for key_f, label_f in [
            ("all", self.tr("all")),
            ("pending", self.tr("pending")),
            ("verified", self.tr("verified")),
            ("rejected", self.tr("rejected")),
            ("published", self.tr("published")),
            ("unpublished", self.tr("unpublished")),
        ]:
            self.make_button(bar, label_f, lambda k=key_f: (filt_v.set(k), draw_props()), variant="secondary", padx=10, pady=5, font_size=9, radius=10).pack(side=self.s_start, padx=3)

        draw_props()

    def _open_reject_reason_dialog(self, property_id: int, on_done: Callable[[], None]) -> None:
        if not self.current_user:
            return
        p = self.palette
        dlg = tk.Toplevel(self)
        dlg.title("Reject Property Verification")
        dlg.geometry("420x230")
        dlg.configure(bg=p["surface"], padx=16, pady=14)
        self.make_label(dlg, "Enter rejection reason for the host:", size=10, weight="bold", fg=p["text"], bg=p["surface"]).pack(anchor=self.a_start, pady=(0, 6))
        txt = tk.Text(dlg, height=4, bg=p["surface_muted"], fg=p["text"], font=self._font(9), relief="flat", highlightthickness=1, highlightbackground=p["border"])
        txt.pack(fill="both", expand=True, pady=(0, 10))

        def confirm() -> None:
            res = self.service.admin_verify_property(self.current_user, property_id, "rejected", txt.get("1.0", "end"))
            self.show_toast(res.message, "success" if res.ok else "error")
            if res.ok:
                dlg.destroy()
                on_done()

        self.make_button(dlg, "Confirm Rejection", confirm, variant="danger").pack(anchor=self.a_end)


def main() -> None:
    app = MaskanApp()
    app.mainloop()


if __name__ == "__main__":
    main()
