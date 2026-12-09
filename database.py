"""
database.py — SQLite persistence tier for MASKAN (Feel At Home).

Implements relational schema with primary keys, foreign keys, unique constraints,
parameterized CRUD operations, and realistic Egyptian demo seed data.
"""

from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Any, Dict, Generator, List, Optional


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "maskan.db")


class DatabaseManager:
    """Manages SQLite connections, schema initialization, seeding, and CRUD."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self.initialize_schema()
        if self.is_empty():
            self.seed_demo_data()

    @contextmanager
    def connect(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    phone TEXT NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT NOT NULL CHECK (role IN ('tenant', 'host', 'admin')),
                    subtype TEXT CHECK (subtype IN ('student', 'worker', 'foreign_guest') OR subtype IS NULL),
                    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive')),
                    university TEXT DEFAULT '',
                    major TEXT DEFAULT '',
                    workplace TEXT DEFAULT '',
                    nationality TEXT DEFAULT '',
                    preferred_language TEXT NOT NULL DEFAULT 'en' CHECK (preferred_language IN ('en', 'ar')),
                    bio TEXT DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS tenant_preferences (
                    user_id INTEGER PRIMARY KEY,
                    preferred_city TEXT DEFAULT '',
                    preferred_neighborhood TEXT DEFAULT '',
                    min_budget INTEGER NOT NULL DEFAULT 1500,
                    max_budget INTEGER NOT NULL DEFAULT 8000,
                    property_types_json TEXT NOT NULL DEFAULT '[]',
                    furnishing TEXT NOT NULL DEFAULT 'any' CHECK (furnishing IN ('furnished', 'unfurnished', 'any')),
                    bedrooms INTEGER NOT NULL DEFAULT 1,
                    bathrooms INTEGER NOT NULL DEFAULT 1,
                    stay_duration TEXT DEFAULT 'Academic Year (9 months)',
                    distance_preference TEXT DEFAULT 'Walking distance (< 15 min)',
                    facilities_json TEXT NOT NULL DEFAULT '[]',
                    university TEXT DEFAULT '',
                    university_distance TEXT DEFAULT '',
                    workplace TEXT DEFAULT '',
                    workplace_distance TEXT DEFAULT '',
                    nationality TEXT DEFAULT '',
                    preferred_language TEXT DEFAULT 'en',
                    onboarding_completed INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS properties (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    host_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    title_ar TEXT NOT NULL DEFAULT '',
                    description TEXT NOT NULL,
                    description_ar TEXT NOT NULL DEFAULT '',
                    property_type TEXT NOT NULL CHECK (
                        property_type IN (
                            'Private Apartment',
                            'Shared Accommodation',
                            'Private Room',
                            'Studio',
                            'Individual Bed',
                            'Host Family'
                        )
                    ),
                    city TEXT NOT NULL,
                    neighborhood TEXT NOT NULL,
                    address TEXT NOT NULL,
                    monthly_rent INTEGER NOT NULL CHECK (monthly_rent > 0),
                    deposit INTEGER NOT NULL DEFAULT 0,
                    utilities TEXT NOT NULL DEFAULT '',
                    contract_type TEXT NOT NULL DEFAULT 'Annual / Academic Lease',
                    bedrooms INTEGER NOT NULL DEFAULT 1,
                    bathrooms INTEGER NOT NULL DEFAULT 1,
                    beds INTEGER NOT NULL DEFAULT 1,
                    furnishing TEXT NOT NULL CHECK (furnishing IN ('furnished', 'unfurnished')),
                    available_date TEXT NOT NULL,
                    stay_duration_min TEXT NOT NULL DEFAULT '3 months',
                    distance_note TEXT NOT NULL DEFAULT '',
                    facilities_json TEXT NOT NULL DEFAULT '[]',
                    house_rules_json TEXT NOT NULL DEFAULT '[]',
                    shared_details_json TEXT DEFAULT NULL,
                    host_family_details_json TEXT DEFAULT NULL,
                    architectural_code TEXT DEFAULT '',
                    verification_status TEXT NOT NULL DEFAULT 'pending'
                        CHECK (verification_status IN ('pending', 'verified', 'rejected')),
                    rejection_reason TEXT DEFAULT '',
                    publication_status TEXT NOT NULL DEFAULT 'published'
                        CHECK (publication_status IN ('draft', 'published', 'unpublished')),
                    availability_status TEXT NOT NULL DEFAULT 'available'
                        CHECK (availability_status IN ('available', 'occupied', 'unavailable')),
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (host_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS property_images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    property_id INTEGER NOT NULL,
                    image_path TEXT NOT NULL,
                    is_primary INTEGER NOT NULL DEFAULT 0,
                    caption TEXT DEFAULT '',
                    FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS favorites (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    property_id INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE (user_id, property_id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS rental_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    property_id INTEGER NOT NULL,
                    tenant_id INTEGER NOT NULL,
                    host_id INTEGER NOT NULL,
                    move_in_date TEXT NOT NULL,
                    stay_duration TEXT NOT NULL,
                    message TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'accepted', 'rejected', 'cancelled')),
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE,
                    FOREIGN KEY (tenant_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (host_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    title_ar TEXT NOT NULL DEFAULT '',
                    body TEXT NOT NULL,
                    body_ar TEXT NOT NULL DEFAULT '',
                    is_read INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS host_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    property_id INTEGER NOT NULL,
                    sender_id INTEGER NOT NULL,
                    recipient_id INTEGER NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE,
                    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (recipient_id) REFERENCES users(id) ON DELETE CASCADE
                );
                """
            )

    def is_empty(self) -> bool:
        with self.connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()
            return (row["cnt"] if row else 0) == 0

    def reset_to_demo(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                DELETE FROM host_messages;
                DELETE FROM notifications;
                DELETE FROM rental_requests;
                DELETE FROM favorites;
                DELETE FROM property_images;
                DELETE FROM properties;
                DELETE FROM tenant_preferences;
                DELETE FROM users;
                DELETE FROM sqlite_sequence;
                """
            )
        self.seed_demo_data()

    def seed_demo_data(self) -> None:
        now = datetime.now()

        def days_ago(n: int) -> str:
            return (now - timedelta(days=n)).strftime("%Y-%m-%d %H:%M")

        with self.connect() as conn:
            # 1. Seed Users (IDs 1..6)
            users = [
                (
                    "Youssef Mahmoud",
                    "tenant@maskan.demo",
                    "+20 101 445 8920",
                    "Maskan2026!",
                    "tenant",
                    "student",
                    "active",
                    "Benha University",
                    "Computer Science",
                    "",
                    "Egyptian",
                    "en",
                    "Third-year Computer Science student looking for quiet furnished housing near campus.",
                    days_ago(42),
                ),
                (
                    "Nadia El-Sayed",
                    "host@maskan.demo",
                    "+20 122 330 7711",
                    "Maskan2026!",
                    "host",
                    None,
                    "active",
                    "",
                    "",
                    "",
                    "Egyptian",
                    "en",
                    "Verified property owner managing student apartments in Benha and boutique studios in Cairo.",
                    days_ago(95),
                ),
                (
                    "Karim Abdelrahman",
                    "admin@maskan.demo",
                    "+20 100 900 1122",
                    "Maskan2026!",
                    "admin",
                    None,
                    "active",
                    "",
                    "",
                    "",
                    "Egyptian",
                    "en",
                    "MASKAN Trust & Verification Administrator.",
                    days_ago(120),
                ),
                (
                    "Salma Hassan",
                    "salma.worker@maskan.demo",
                    "+20 111 782 3409",
                    "Maskan2026!",
                    "tenant",
                    "worker",
                    "active",
                    "",
                    "",
                    "Smart Village / Dokki Tech Hub",
                    "Egyptian",
                    "en",
                    "UX Researcher working hybrid in Giza and Cairo.",
                    days_ago(25),
                ),
                (
                    "Lukas Weber",
                    "lukas.guest@maskan.demo",
                    "+20 155 612 9084",
                    "Maskan2026!",
                    "tenant",
                    "foreign_guest",
                    "active",
                    "",
                    "",
                    "",
                    "German",
                    "en",
                    "Visiting researcher spending 6 months in Cairo.",
                    days_ago(14),
                ),
                (
                    "Tarek Mansour",
                    "tarek.host@maskan.demo",
                    "+20 109 874 2210",
                    "Maskan2026!",
                    "host",
                    None,
                    "active",
                    "",
                    "",
                    "",
                    "Egyptian",
                    "en",
                    "Hospitality host in Alexandria and Giza.",
                    days_ago(60),
                ),
            ]
            conn.executemany(
                """
                INSERT INTO users (
                    full_name, email, phone, password, role, subtype, status,
                    university, major, workplace, nationality, preferred_language, bio, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                users,
            )

            # 2. Seed Tenant Preferences
            prefs = [
                (
                    1,
                    "Benha",
                    "Al-Ahram",
                    1800,
                    4200,
                    json.dumps(["Private Room", "Shared Accommodation", "Studio"]),
                    "furnished",
                    1,
                    1,
                    "Academic Year (9 months)",
                    "Walking distance (< 15 min)",
                    json.dumps(["High-Speed Wi-Fi", "Study Desk", "Air Conditioning", "Washing Machine", "Balcony"]),
                    "Benha University",
                    "Walking distance (< 15 min)",
                    "",
                    "",
                    "Egyptian",
                    "en",
                    1,
                ),
                (
                    4,
                    "Giza",
                    "Dokki",
                    8500,
                    16000,
                    json.dumps(["Private Apartment", "Studio"]),
                    "furnished",
                    2,
                    1,
                    "12 months",
                    "Short transit (< 25 min)",
                    json.dumps(["High-Speed Wi-Fi", "Air Conditioning", "Elevator", "Security"]),
                    "",
                    "",
                    "Dokki Tech Hub",
                    "Short transit (< 25 min)",
                    "Egyptian",
                    "en",
                    1,
                ),
                (
                    5,
                    "Cairo",
                    "Heliopolis",
                    5000,
                    14000,
                    json.dumps(["Host Family", "Studio", "Private Room"]),
                    "furnished",
                    1,
                    1,
                    "6 months",
                    "Short transit (< 25 min)",
                    json.dumps(["High-Speed Wi-Fi", "Meals Available", "Air Conditioning"]),
                    "",
                    "",
                    "",
                    "",
                    "German",
                    "en",
                    1,
                ),
            ]
            conn.executemany(
                """
                INSERT INTO tenant_preferences (
                    user_id, preferred_city, preferred_neighborhood, min_budget, max_budget,
                    property_types_json, furnishing, bedrooms, bathrooms, stay_duration,
                    distance_preference, facilities_json, university, university_distance,
                    workplace, workplace_distance, nationality, preferred_language, onboarding_completed
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                prefs,
            )

            # 3. Seed Properties (10 fictional Egyptian sample listings calibrated to realistic EGP market rents)
            properties = [
                # ID 1 — Benha Student Private Room (Budget/Modest)
                (
                    2,
                    "Modest Furnished Student Room near Benha University",
                    "غرفة طلابية مفروشة قرب جامعة بنها",
                    "Fictional sample listing: Practical single student bedroom inside a clean 3-room apartment 7 minutes on foot from Benha University. Ceramic tile floor, wooden single bed, study desk, 2-door wardrobe, split AC, and narrow balcony overlooking neighboring Benha buildings.",
                    "نموذج إعلان تجريبي: غرفة طلابية عملية ونظيفة داخل شقة من ٣ غرف على بُعد ٧ دقائق سيراً من جامعة بنها، بأرضية سيراميك وسرير خشبي ومكتب مذاكرة ودولاب وتكييف سبليت وشرفة.",
                    "Private Room",
                    "Benha",
                    "Al-Ahram",
                    "14 Al-Ahram St., Floor 3, Benha, Qalyubia",
                    3200,
                    3200,
                    "Water & building maintenance included; electricity/Wi-Fi split monthly",
                    "Academic Semester or 9-Month Lease",
                    1,
                    1,
                    1,
                    "furnished",
                    "2026-09-01",
                    "6 months",
                    "7 min walk to Benha University",
                    json.dumps(["High-Speed Wi-Fi", "Study Desk", "Air Conditioning", "Balcony", "Washing Machine"]),
                    json.dumps(["Quiet hours after 11:00 PM", "No smoking indoors", "No overnight unapproved guests"]),
                    None,
                    None,
                    "BENHA-ALAHRAM-01",
                    "verified",
                    "",
                    "published",
                    "available",
                    days_ago(5),
                ),
                # ID 2 — Zamalek Renovated Studio (Upper-Mid)
                (
                    2,
                    "Renovated Parquet Studio in Central Zamalek",
                    "ستوديو مجدد بأرضية باركيه في الزمالك",
                    "Fictional sample listing: Tastefully renovated studio in a classic residential building in Zamalek. Original herringbone parquet floors, tall wooden balcony windows overlooking leafy streets, compact open kitchenette with washing machine, and split AC for young professionals or visiting researchers.",
                    "نموذج إعلان تجريبي: ستوديو مجدد في عمارة سكنية كلاسيكية بالزمالك، يتميز بأرضية باركيه ونوافذ خشبية عالية ومطبخ أمريكي مدمج بغسالة ملابس وتكييف، مناسب للموظفين والباحثين.",
                    "Studio",
                    "Cairo",
                    "Zamalek",
                    "26 Hassan Sabry St., Zamalek, Cairo",
                    12500,
                    12500,
                    "Building fees & internet included; electricity prepaid meter",
                    "6 or 12-Month Contract",
                    1,
                    1,
                    1,
                    "furnished",
                    "2026-08-15",
                    "3 months",
                    "12 min drive to Downtown Cairo",
                    json.dumps(["High-Speed Wi-Fi", "Air Conditioning", "Kitchenette", "Washing Machine", "Elevator", "Security"]),
                    json.dumps(["No pets", "Respect building quiet hours", "Copy of National ID or Passport required"]),
                    None,
                    None,
                    "CAIRO-ZAMALEK-02",
                    "verified",
                    "",
                    "published",
                    "available",
                    days_ago(9),
                ),
                # ID 3 — Dokki Giza 2-Bedroom Furnished Apartment (Mid-Upper)
                (
                    6,
                    "Furnished 2-Bedroom Apartment in Dokki",
                    "شقة مفروشة غرفتين وصالة في الدقي",
                    "Fictional sample listing: Comfortable middle-to-upper-middle-class 2-bedroom flat off Al-Mesaha Square in Dokki. Glossy porcelain floors, L-shaped living sofa (rekna), 6-chair dining table, full kitchen, split AC, and sunlit balcony.",
                    "نموذج إعلان تجريبي: شقة مريحة غرفتين نوم بالقرب من ميدان المساحة بالدقي، بأرضيات بورسلين وركنة معيشة وسفرة وتكييف سبليت وبلكونة مشمسة.",
                    "Private Apartment",
                    "Giza",
                    "Dokki",
                    "18 Al-Mesaha St., Dokki, Giza",
                    13500,
                    15000,
                    "Building maintenance included; electricity, gas & water billed by meter",
                    "12-Month Standard Lease",
                    2,
                    2,
                    2,
                    "furnished",
                    "2026-09-01",
                    "12 months",
                    "6 min walk to Dokki Metro Station",
                    json.dumps(["High-Speed Wi-Fi", "Air Conditioning", "Washing Machine", "Elevator", "Security", "Balcony"]),
                    json.dumps(["Families or working professionals preferred", "No subletting without written consent"]),
                    None,
                    None,
                    "GIZA-DOKKI-03",
                    "verified",
                    "",
                    "published",
                    "available",
                    days_ago(12),
                ),
                # ID 4 — Alexandria Shared Student Flat (Budget/Modest)
                (
                    6,
                    "Stanley Corniche Sea-View Shared Student Flat",
                    "شقة طلابية مشتركة بإطلالة بحرية في ستانلي",
                    "Fictional sample listing: Everyday furnished 3-bedroom coastal flat in Stanley shared among university students. Practical ceramic tile living room, two sofas, dining table, split AC, laundry, and balcony overlooking neighboring buildings and the Mediterranean Corniche.",
                    "نموذج إعلان تجريبي: شقة طلابية مفروشة ٣ غرف للسكن المشترك في ستانلي بالإسكندرية، بصالة عملية وسفرة وتكييف وبلكونة تطل على البحر وكورنيش الإسكندرية.",
                    "Shared Accommodation",
                    "Alexandria",
                    "Stanley",
                    "104 El-Geish Rd., Stanley, Alexandria",
                    3000,
                    3000,
                    "Wi-Fi & water included; electricity split equally among flatmates",
                    "Academic Year or Flexible Monthly",
                    3,
                    2,
                    4,
                    "furnished",
                    "2026-08-20",
                    "3 months",
                    "15 min transit to Alexandria University",
                    json.dumps(["High-Speed Wi-Fi", "Air Conditioning", "Balcony", "Washing Machine", "Kitchenette", "Sea View"]),
                    json.dumps(["Shared cleaning schedule", "Quiet study environment", "No smoking in bedrooms"]),
                    json.dumps({
                        "availableBeds": 2,
                        "roomType": "Double",
                        "sharedFacilities": ["Shared Kitchen", "Sea-View Living Room", "Laundry Area", "2 Bathrooms"]
                    }),
                    None,
                    "ALEX-STANLEY-04",
                    "verified",
                    "",
                    "published",
                    "available",
                    days_ago(7),
                ),
                # ID 5 — Heliopolis Egyptian Family Host Room (Mid-Range w/ Meals)
                (
                    2,
                    "El-Korba Egyptian Family Host Room (Meals Included)",
                    "غرفة ضيافة في منزل عائلي مصري بالكوربة",
                    "Fictional sample listing: Respectable private guest bedroom in a warm Egyptian family home in El-Korba, Heliopolis. Classic beech-wood bed and wardrobe, Egyptian rug, shuttered balcony window, split AC, ceiling fan, plus daily home-cooked breakfast & dinner.",
                    "نموذج إعلان تجريبي: غرفة خاصة دافئة لدى عائلة مصرية محترمة في الكوربة بمصر الجديدة، بأثاث خشبي كلاسيكي وشباك شيش وتكييف، شاملة الإفطار والعشاء والإنترنت.",
                    "Host Family",
                    "Cairo",
                    "Heliopolis",
                    "9 Baghdad St., El-Korba, Heliopolis, Cairo",
                    6500,
                    5000,
                    "All utilities, Wi-Fi, and daily breakfast & dinner included",
                    "Monthly or Semester Stay",
                    1,
                    1,
                    1,
                    "furnished",
                    "2026-08-10",
                    "1 month",
                    "5 min walk to Al-Ahram Metro & Korba cafes",
                    json.dumps(["High-Speed Wi-Fi", "Meals Available", "Air Conditioning", "Private Bathroom", "Laundry"]),
                    json.dumps(["Respect family mealtimes", "No indoor smoking", "Advance notice for late return"]),
                    None,
                    json.dumps({
                        "privateRoomDetails": "Private bedroom with classic Egyptian wooden wardrobe, patterned rug, AC, and dedicated bath.",
                        "mealsIncluded": True,
                        "wifiIncluded": True,
                        "familyRules": "Family home environment; guests welcome until 10 PM in living salon."
                    }),
                    "CAIRO-KORBA-05",
                    "verified",
                    "",
                    "published",
                    "available",
                    days_ago(16),
                ),
                # ID 6 — Maadi Degla Modern Premium Flat (Premium Tier)
                (
                    2,
                    "Degla Maadi Modern Balcony Apartment (Premium)",
                    "شقة حديثة بتراس أخضر في دجلة المعادي (فئة مميزة)",
                    "Fictional sample listing: Upper-tier modern 1-bedroom apartment in leafy Degla, Maadi. Wood-look porcelain floors, contemporary open granite kitchen with built-in oven, comfortable sectional sofa, and wide tiled balcony filled with bougainvillea overlooking quiet residential streets.",
                    "نموذج إعلان تجريبي: شقة عصرية راقية في دجلة المعادي، بمطبخ مفتوح بسطح جرانيت وأرضيات حديثة وتراس واسع مزروع بالزهور مطل على شوارع المعادي الهادئة.",
                    "Private Apartment",
                    "Cairo",
                    "Maadi",
                    "11 Street 216, Degla, Maadi, Cairo",
                    18500,
                    20000,
                    "Building & plant maintenance and fiber internet included",
                    "6 or 12-Month Lease",
                    1,
                    1,
                    1,
                    "furnished",
                    "2026-09-01",
                    "6 months",
                    "10 min walk to Maadi Metro",
                    json.dumps(["High-Speed Wi-Fi", "Balcony", "Air Conditioning", "Washing Machine", "Kitchenette", "Elevator"]),
                    json.dumps(["Quiet residential building", "Small pets upon host approval"]),
                    None,
                    None,
                    "CAIRO-MAADI-06",
                    "verified",
                    "",
                    "published",
                    "available",
                    days_ago(3),
                ),
                # ID 7 — Benha Individual Student Bed (Budget Tier)
                (
                    2,
                    "Benha El-Gedida Individual Student Bed",
                    "سرير طلابي فردي في بنها الجديدة",
                    "Fictional sample listing: Clean, budget-friendly single bed inside a twin student room in Benha El-Gedida. Each student gets a lockable wardrobe, personal study desk, Wi-Fi, and shared kitchen 10 minutes on foot from Benha University.",
                    "نموذج إعلان تجريبي: سرير فردي نظيف واقتصادي داخل غرفة مزدوجة في بنها الجديدة مع خزانة مقفلة ومكتب مذاكرة خاص وإنترنت على بُعد ١٠ دقائق من الجامعة.",
                    "Individual Bed",
                    "Benha",
                    "Benha El-Gedida",
                    "32 El-Shaheed Farid Nada St., Benha",
                    1850,
                    1850,
                    "Water & internet included; electricity shared among 4 students",
                    "Semester (4.5 months) or Annual",
                    2,
                    1,
                    4,
                    "furnished",
                    "2026-09-05",
                    "4 months",
                    "10 min walk to Benha University",
                    json.dumps(["High-Speed Wi-Fi", "Study Desk", "Washing Machine", "Security"]),
                    json.dumps(["Female/Male building wing rules apply", "Quiet study hours 9 PM - 7 AM"]),
                    json.dumps({
                        "availableBeds": 1,
                        "roomType": "Double",
                        "sharedFacilities": ["Shared Study Hall", "Kitchen", "2 Refrigerators", "Washing Machine"]
                    }),
                    None,
                    "ARCH-BNH-07",
                    "verified",
                    "",
                    "published",
                    "available",
                    days_ago(2),
                ),
                # ID 8 — Giza Mohandessin Unfurnished 3BR Family Flat
                (
                    6,
                    "Mohandessin Unfurnished 3-Bedroom Family Flat",
                    "شقة غير مفروشة ٣ غرف في المهندسين",
                    "Fictional sample listing: Well-maintained unfurnished 3-bedroom apartment near Lebanon Square, Mohandessin. Bright reception area, elevator access, natural gas installed, and long-term lease terms for tenants bringing their own furniture.",
                    "نموذج إعلان تجريبي: شقة غير مفروشة بحالة ممتازة ٣ غرف نوم بالقرب من ميدان لبنان بالمهندسين مع مصعد وغاز طبيعي.",
                    "Private Apartment",
                    "Giza",
                    "Mohandessin",
                    "45 Shehab St., Mohandessin, Giza",
                    9500,
                    19000,
                    "Tenant pays electricity, water, and natural gas directly",
                    "Annual Renewable Lease",
                    3,
                    2,
                    0,
                    "unfurnished",
                    "2026-09-15",
                    "12 months",
                    "10 min to Lebanon Square transit hub",
                    json.dumps(["Elevator", "Balcony", "Security"]),
                    json.dumps(["Long-term lease minimum 12 months", "No commercial activity"]),
                    None,
                    None,
                    "ARCH-GIZ-08",
                    "verified",
                    "",
                    "published",
                    "occupied",
                    days_ago(20),
                ),
                # ID 9 — Pending Verification Listing in Alexandria Smouha
                (
                    6,
                    "Smouha Green Plaza Compact Student Studio",
                    "ستوديو طلابي مريح في سموحة",
                    "Fictional sample listing: Compact furnished studio beside Smouha Club and Green Plaza. Includes mini-fridge, study desk, split AC, and elevator access. Submitted for MASKAN verification review.",
                    "نموذج إعلان تجريبي: ستوديو طلابي مدمج بجوار نادي سموحة وجرين بلازا، مزود بتكييف ومكتب مريح ومصعد.",
                    "Studio",
                    "Alexandria",
                    "Smouha",
                    "7 Fawzy Moaz St., Smouha, Alexandria",
                    5200,
                    5200,
                    "Building maintenance included",
                    "6-Month or Annual Lease",
                    1,
                    1,
                    1,
                    "furnished",
                    "2026-09-10",
                    "6 months",
                    "12 min tram to Alexandria University",
                    json.dumps(["High-Speed Wi-Fi", "Air Conditioning", "Study Desk", "Elevator"]),
                    json.dumps(["No smoking", "ID verification required"]),
                    None,
                    None,
                    "ARCH-ALX-09",
                    "pending",
                    "",
                    "published",
                    "available",
                    days_ago(1),
                ),
                # ID 10 — Rejected Verification Example in Cairo Nasr City
                (
                    2,
                    "Nasr City Shared Annex Room",
                    "غرفة مشتركة في مدينة نصر",
                    "Fictional sample listing: Compact shared room near Abbas El-Akkad. Needs updated utility documentation and clearer house rules before public listing.",
                    "نموذج إعلان تجريبي: غرفة مشتركة مدمجة قرب عباس العقاد تحتاج تحديث بيانات المرافق.",
                    "Shared Accommodation",
                    "Cairo",
                    "Nasr City",
                    "19 Abbas El-Akkad St., Nasr City, Cairo",
                    2600,
                    2600,
                    "Utilities not specified",
                    "Monthly",
                    1,
                    1,
                    2,
                    "furnished",
                    "2026-09-01",
                    "1 month",
                    "15 min to Al-Azhar University",
                    json.dumps(["High-Speed Wi-Fi"]),
                    json.dumps(["Standard rules"]),
                    json.dumps({
                        "availableBeds": 2,
                        "roomType": "Double",
                        "sharedFacilities": ["Kitchenette", "Shared Bathroom"]
                    }),
                    None,
                    "ARCH-CAI-10",
                    "rejected",
                    "Missing exact utility fee breakdown and verified ownership deed photo.",
                    "unpublished",
                    "unavailable",
                    days_ago(18),
                ),
            ]

            conn.executemany(
                """
                INSERT INTO properties (
                    host_id, title, title_ar, description, description_ar,
                    property_type, city, neighborhood, address, monthly_rent,
                    deposit, utilities, contract_type, bedrooms, bathrooms, beds,
                    furnishing, available_date, stay_duration_min, distance_note,
                    facilities_json, house_rules_json, shared_details_json,
                    host_family_details_json, architectural_code,
                    verification_status, rejection_reason, publication_status,
                    availability_status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                properties,
            )

            # 4. Seed Property Images (1 unique authentic Egyptian photograph per flagship property 1..6)
            images = [
                (1, "src/assets/images/egypt_benha_student_room_1796775569681.jpg", 1, "Modest student room with balcony in Benha"),
                (2, "src/assets/images/egypt_zamalek_studio_1796775572903.jpg", 1, "Renovated parquet studio in Zamalek"),
                (3, "src/assets/images/egypt_dokki_2br_flat_1796775572892.jpg", 1, "Furnished Dokki living and dining room"),
                (4, "src/assets/images/egypt_alex_shared_flat_1796775570336.jpg", 1, "Stanley shared student lounge with Corniche view"),
                (5, "src/assets/images/egypt_heliopolis_family_room_1796775570950.jpg", 1, "El-Korba Egyptian host family guest bedroom"),
                (6, "src/assets/images/egypt_maadi_premium_flat_1796775573671.jpg", 1, "Degla Maadi modern flat and balcony"),
            ]
            conn.executemany(
                """
                INSERT INTO property_images (property_id, image_path, is_primary, caption)
                VALUES (?, ?, ?, ?)
                """,
                images,
            )

            # 5. Seed Favorites
            favorites = [
                (1, 1, days_ago(3)),
                (1, 7, days_ago(1)),
                (4, 3, days_ago(4)),
                (5, 5, days_ago(2)),
            ]
            conn.executemany(
                "INSERT INTO favorites (user_id, property_id, created_at) VALUES (?, ?, ?)",
                favorites,
            )

            # 6. Seed Rental Requests
            requests = [
                (
                    1,
                    1,
                    2,
                    "2026-09-01",
                    "Academic Year (9 months)",
                    "Hello Nadia, I am a CS student at Benha University and would love to inspect the room this week.",
                    "pending",
                    days_ago(2),
                ),
                (
                    4,
                    1,
                    6,
                    "2026-09-05",
                    "6 months",
                    "Interested for a summer internship stay in Alexandria.",
                    "rejected",
                    days_ago(10),
                ),
                (
                    3,
                    4,
                    6,
                    "2026-09-01",
                    "12 months",
                    "Working nearby in Dokki and ready to sign a 12-month lease.",
                    "pending",
                    days_ago(1),
                ),
                (
                    8,
                    4,
                    6,
                    "2026-08-01",
                    "12 months",
                    "Looking to move in with family next month.",
                    "accepted",
                    days_ago(19),
                ),
            ]
            conn.executemany(
                """
                INSERT INTO rental_requests (
                    property_id, tenant_id, host_id, move_in_date, stay_duration, message, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                requests,
            )

            # 7. Seed Notifications
            notifications = [
                (
                    1,
                    "Welcome to MASKAN",
                    "مرحباً بك في مسكن",
                    "Your Benha student preferences are saved. Check your 90%+ matches!",
                    "تم حفظ تفضيلاتك في بنها. تصفح أفضل العقارات المطابقة لك!",
                    0,
                    days_ago(2),
                ),
                (
                    2,
                    "New Rental Request Received",
                    "تم استلام طلب إيجار جديد",
                    "Youssef Mahmoud requested 'Modest Furnished Student Room near Benha University'.",
                    "أرسل يوسف محمود طلباً لحجز الغرفة الطلابية قرب جامعة بنها.",
                    0,
                    days_ago(2),
                ),
                (
                    3,
                    "1 Listing Pending Verification",
                    "عقار واحد بانتظار المراجعة",
                    "Smouha Green Plaza Compact Student Studio is awaiting admin verification.",
                    "ستوديو طلابي مريح في سموحة بانتظار المراجعة والتحقق.",
                    0,
                    days_ago(1),
                ),
            ]
            conn.executemany(
                """
                INSERT INTO notifications (user_id, title, title_ar, body, body_ar, is_read, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                notifications,
            )

    # ------------------------------------------------------------------
    # Users CRUD
    # ------------------------------------------------------------------
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            return dict(row) if row else None

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (email.strip(),)).fetchone()
            return dict(row) if row else None

    def list_users(self, role: Optional[str] = None, search: str = "") -> List[Dict[str, Any]]:
        query = "SELECT * FROM users WHERE 1=1"
        params: List[Any] = []
        if role and role != "all":
            query += " AND role = ?"
            params.append(role)
        if search.strip():
            term = f"%{search.strip()}%"
            query += " AND (full_name LIKE ? OR email LIKE ? OR phone LIKE ?)"
            params.extend([term, term, term])
        query += " ORDER BY id ASC"
        with self.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def create_user(self, data: Dict[str, Any]) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO users (
                    full_name, email, phone, password, role, subtype, status,
                    university, major, workplace, nationality, preferred_language, bio, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["full_name"],
                    data["email"].strip().lower(),
                    data["phone"],
                    data["password"],
                    data["role"],
                    data.get("subtype"),
                    data.get("status", "active"),
                    data.get("university", ""),
                    data.get("major", ""),
                    data.get("workplace", ""),
                    data.get("nationality", ""),
                    data.get("preferred_language", "en"),
                    data.get("bio", ""),
                    data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M")),
                ),
            )
            return int(cur.lastrowid)

    def update_user(self, user_id: int, fields: Dict[str, Any]) -> None:
        if not fields:
            return
        allowed = {
            "full_name",
            "phone",
            "password",
            "status",
            "subtype",
            "university",
            "major",
            "workplace",
            "nationality",
            "preferred_language",
            "bio",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return
        set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
        values = list(updates.values()) + [user_id]
        with self.connect() as conn:
            conn.execute(f"UPDATE users SET {set_clause} WHERE id = ?", values)

    # ------------------------------------------------------------------
    # Tenant Preferences CRUD
    # ------------------------------------------------------------------
    def get_tenant_preferences(self, user_id: int) -> Optional[Dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM tenant_preferences WHERE user_id = ?", (user_id,)).fetchone()
            return dict(row) if row else None

    def upsert_tenant_preferences(self, user_id: int, data: Dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO tenant_preferences (
                    user_id, preferred_city, preferred_neighborhood, min_budget, max_budget,
                    property_types_json, furnishing, bedrooms, bathrooms, stay_duration,
                    distance_preference, facilities_json, university, university_distance,
                    workplace, workplace_distance, nationality, preferred_language, onboarding_completed
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    preferred_city = excluded.preferred_city,
                    preferred_neighborhood = excluded.preferred_neighborhood,
                    min_budget = excluded.min_budget,
                    max_budget = excluded.max_budget,
                    property_types_json = excluded.property_types_json,
                    furnishing = excluded.furnishing,
                    bedrooms = excluded.bedrooms,
                    bathrooms = excluded.bathrooms,
                    stay_duration = excluded.stay_duration,
                    distance_preference = excluded.distance_preference,
                    facilities_json = excluded.facilities_json,
                    university = excluded.university,
                    university_distance = excluded.university_distance,
                    workplace = excluded.workplace,
                    workplace_distance = excluded.workplace_distance,
                    nationality = excluded.nationality,
                    preferred_language = excluded.preferred_language,
                    onboarding_completed = excluded.onboarding_completed
                """,
                (
                    user_id,
                    data.get("preferred_city", ""),
                    data.get("preferred_neighborhood", ""),
                    int(data.get("min_budget", 1500)),
                    int(data.get("max_budget", 8000)),
                    json.dumps(data.get("property_types", [])),
                    data.get("furnishing", "any"),
                    int(data.get("bedrooms", 1)),
                    int(data.get("bathrooms", 1)),
                    data.get("stay_duration", "Academic Year (9 months)"),
                    data.get("distance_preference", "Walking distance (< 15 min)"),
                    json.dumps(data.get("facilities", [])),
                    data.get("university", ""),
                    data.get("university_distance", ""),
                    data.get("workplace", ""),
                    data.get("workplace_distance", ""),
                    data.get("nationality", ""),
                    data.get("preferred_language", "en"),
                    1 if data.get("onboarding_completed", True) else 0,
                ),
            )

    # ------------------------------------------------------------------
    # Properties & Images CRUD
    # ------------------------------------------------------------------
    def _hydrate_property(self, conn: sqlite3.Connection, row: sqlite3.Row) -> Dict[str, Any]:
        item = dict(row)
        imgs = conn.execute(
            "SELECT * FROM property_images WHERE property_id = ? ORDER BY is_primary DESC, id ASC",
            (item["id"],),
        ).fetchall()
        item["images"] = [dict(img) for img in imgs]
        host = conn.execute("SELECT id, full_name, phone, email, bio FROM users WHERE id = ?", (item["host_id"],)).fetchone()
        item["host"] = dict(host) if host else {}
        return item

    def list_properties(self) -> List[Dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM properties ORDER BY created_at DESC, id DESC").fetchall()
            return [self._hydrate_property(conn, r) for r in rows]

    def get_property_by_id(self, property_id: int) -> Optional[Dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM properties WHERE id = ?", (property_id,)).fetchone()
            return self._hydrate_property(conn, row) if row else None

    def create_property(self, data: Dict[str, Any], images: List[Dict[str, Any]]) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO properties (
                    host_id, title, title_ar, description, description_ar,
                    property_type, city, neighborhood, address, monthly_rent,
                    deposit, utilities, contract_type, bedrooms, bathrooms, beds,
                    furnishing, available_date, stay_duration_min, distance_note,
                    facilities_json, house_rules_json, shared_details_json,
                    host_family_details_json, architectural_code,
                    verification_status, rejection_reason, publication_status,
                    availability_status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["host_id"],
                    data["title"],
                    data.get("title_ar", ""),
                    data["description"],
                    data.get("description_ar", ""),
                    data["property_type"],
                    data["city"],
                    data["neighborhood"],
                    data["address"],
                    int(data["monthly_rent"]),
                    int(data.get("deposit", 0)),
                    data.get("utilities", ""),
                    data.get("contract_type", "Annual / Academic Lease"),
                    int(data.get("bedrooms", 1)),
                    int(data.get("bathrooms", 1)),
                    int(data.get("beds", 1)),
                    data.get("furnishing", "furnished"),
                    data["available_date"],
                    data.get("stay_duration_min", "3 months"),
                    data.get("distance_note", ""),
                    json.dumps(data.get("facilities", [])),
                    json.dumps(data.get("house_rules", [])),
                    json.dumps(data["shared_details"]) if data.get("shared_details") else None,
                    json.dumps(data["host_family_details"]) if data.get("host_family_details") else None,
                    data.get("architectural_code", f"ARCH-{data['city'][:3].upper()}"),
                    data.get("verification_status", "pending"),
                    data.get("rejection_reason", ""),
                    data.get("publication_status", "published"),
                    data.get("availability_status", "available"),
                    data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M")),
                ),
            )
            prop_id = int(cur.lastrowid)
            for idx, img in enumerate(images):
                conn.execute(
                    """
                    INSERT INTO property_images (property_id, image_path, is_primary, caption)
                    VALUES (?, ?, ?, ?)
                    """,
                    (prop_id, img["image_path"], 1 if img.get("is_primary") or idx == 0 else 0, img.get("caption", "")),
                )
            return prop_id

    def update_property(self, property_id: int, data: Dict[str, Any], images: Optional[List[Dict[str, Any]]] = None) -> None:
        with self.connect() as conn:
            allowed_scalar = {
                "title",
                "title_ar",
                "description",
                "description_ar",
                "property_type",
                "city",
                "neighborhood",
                "address",
                "monthly_rent",
                "deposit",
                "utilities",
                "contract_type",
                "bedrooms",
                "bathrooms",
                "beds",
                "furnishing",
                "available_date",
                "stay_duration_min",
                "distance_note",
                "verification_status",
                "rejection_reason",
                "publication_status",
                "availability_status",
            }
            updates: Dict[str, Any] = {k: v for k, v in data.items() if k in allowed_scalar}
            if "facilities" in data:
                updates["facilities_json"] = json.dumps(data["facilities"])
            if "house_rules" in data:
                updates["house_rules_json"] = json.dumps(data["house_rules"])
            if "shared_details" in data:
                updates["shared_details_json"] = json.dumps(data["shared_details"]) if data["shared_details"] else None
            if "host_family_details" in data:
                updates["host_family_details_json"] = json.dumps(data["host_family_details"]) if data["host_family_details"] else None

            if updates:
                set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
                values = list(updates.values()) + [property_id]
                conn.execute(f"UPDATE properties SET {set_clause} WHERE id = ?", values)

            if images is not None:
                conn.execute("DELETE FROM property_images WHERE property_id = ?", (property_id,))
                has_primary = any(img.get("is_primary") for img in images)
                for idx, img in enumerate(images):
                    is_pri = 1 if (img.get("is_primary") or (not has_primary and idx == 0)) else 0
                    conn.execute(
                        """
                        INSERT INTO property_images (property_id, image_path, is_primary, caption)
                        VALUES (?, ?, ?, ?)
                        """,
                        (property_id, img["image_path"], is_pri, img.get("caption", "")),
                    )

    def delete_property(self, property_id: int) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM properties WHERE id = ?", (property_id,))

    # ------------------------------------------------------------------
    # Favorites CRUD
    # ------------------------------------------------------------------
    def list_favorites(self, user_id: int) -> List[int]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT property_id FROM favorites WHERE user_id = ? ORDER BY created_at DESC",
                (user_id,),
            ).fetchall()
            return [int(r["property_id"]) for r in rows]

    def add_favorite(self, user_id: int, property_id: int) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO favorites (user_id, property_id, created_at) VALUES (?, ?, ?)",
                (user_id, property_id, datetime.now().strftime("%Y-%m-%d %H:%M")),
            )

    def remove_favorite(self, user_id: int, property_id: int) -> None:
        with self.connect() as conn:
            conn.execute("DELETE FROM favorites WHERE user_id = ? AND property_id = ?", (user_id, property_id))

    # ------------------------------------------------------------------
    # Rental Requests CRUD
    # ------------------------------------------------------------------
    def list_rental_requests(
        self,
        tenant_id: Optional[int] = None,
        host_id: Optional[int] = None,
        property_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        query = """
            SELECT rr.*,
                   p.title AS property_title,
                   p.title_ar AS property_title_ar,
                   p.city AS property_city,
                   p.neighborhood AS property_neighborhood,
                   p.monthly_rent AS property_rent,
                   p.availability_status AS property_availability,
                   t.full_name AS tenant_name,
                   t.email AS tenant_email,
                   t.phone AS tenant_phone,
                   t.subtype AS tenant_subtype,
                   t.university AS tenant_university,
                   t.workplace AS tenant_workplace,
                   t.nationality AS tenant_nationality,
                   h.full_name AS host_name,
                   h.phone AS host_phone
            FROM rental_requests rr
            JOIN properties p ON rr.property_id = p.id
            JOIN users t ON rr.tenant_id = t.id
            JOIN users h ON rr.host_id = h.id
            WHERE 1=1
        """
        params: List[Any] = []
        if tenant_id is not None:
            query += " AND rr.tenant_id = ?"
            params.append(tenant_id)
        if host_id is not None:
            query += " AND rr.host_id = ?"
            params.append(host_id)
        if property_id is not None:
            query += " AND rr.property_id = ?"
            params.append(property_id)
        query += " ORDER BY rr.created_at DESC, rr.id DESC"
        with self.connect() as conn:
            return [dict(r) for r in conn.execute(query, params).fetchall()]

    def get_rental_request_by_id(self, request_id: int) -> Optional[Dict[str, Any]]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM rental_requests WHERE id = ?", (request_id,)).fetchone()
            return dict(row) if row else None

    def create_rental_request(self, data: Dict[str, Any]) -> int:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO rental_requests (
                    property_id, tenant_id, host_id, move_in_date, stay_duration, message, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
                """,
                (
                    data["property_id"],
                    data["tenant_id"],
                    data["host_id"],
                    data["move_in_date"],
                    data["stay_duration"],
                    data.get("message", ""),
                    datetime.now().strftime("%Y-%m-%d %H:%M"),
                ),
            )
            return int(cur.lastrowid)

    def update_rental_request_status(self, request_id: int, status: str) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE rental_requests SET status = ? WHERE id = ?", (status, request_id))

    # ------------------------------------------------------------------
    # Notifications & Host Messages CRUD
    # ------------------------------------------------------------------
    def list_notifications(self, user_id: int) -> List[Dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 25",
                (user_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def add_notification(self, user_id: int, title: str, title_ar: str, body: str, body_ar: str) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO notifications (user_id, title, title_ar, body, body_ar, is_read, created_at)
                VALUES (?, ?, ?, ?, ?, 0, ?)
                """,
                (user_id, title, title_ar, body, body_ar, datetime.now().strftime("%Y-%m-%d %H:%M")),
            )

    def mark_notifications_read(self, user_id: int) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))

    def create_host_message(self, property_id: int, sender_id: int, recipient_id: int, message: str) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO host_messages (property_id, sender_id, recipient_id, message, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (property_id, sender_id, recipient_id, message, datetime.now().strftime("%Y-%m-%d %H:%M")),
            )
