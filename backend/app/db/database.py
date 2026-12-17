import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.core.config import settings

DISEASE_CATALOG = {
    "late_blight": {
        "crop": "طماطم / بطاطا",
        "name_ar": "اللفحة المتأخرة",
        "name_en": "Late Blight",
        "severity": "high",
        "treatment": [
            "رش مبيد نحاسي أو مانكوزيب بتركيز 2 غ/لتر كل 7 أيام.",
            "إزالة الأوراق المصابة وحرقها بعيداً عن الحقل.",
            "تقليل الرطوبة السطحية عبر الري بالتنقيط صباحاً.",
        ],
        "prevention": [
            "استخدام أصناف مقاومة وشهادات بذور خالية من الفطريات.",
            "تدوير المحاصيل مع تجنب زراعة الباذنجانيات المتتالية.",
        ],
    },
    "powdery_mildew": {
        "crop": "خيار / كوسا / عنب",
        "name_ar": "البياض الدقيقي",
        "name_en": "Powdery Mildew",
        "severity": "medium",
        "treatment": [
            "رش محلول بيكربونات البوتاسيوم 5 غ/لتر أو مبيد كبريتي.",
            "تحسين التهوية وإزالة النموات الزائدة.",
        ],
        "prevention": [
            "تنظيم المسافات بين الصفوف وتجنب الري العلوي.",
        ],
    },
    "healthy": {
        "crop": "نبات سليم",
        "name_ar": "نبات سليم",
        "name_en": "Healthy",
        "severity": "low",
        "treatment": ["لا توجد إجراءات علاجية مطلوبة."],
        "prevention": ["الاستمرار في الري المتوازن والمراقبة الدورية."],
    },
}


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                temperature REAL,
                soil_moisture REAL,
                humidity REAL,
                timestamp TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS field_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop TEXT NOT NULL,
                area_donums REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    path = db_path or settings.db_path
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
