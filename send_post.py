
# -*- coding: utf-8 -*-
"""Eskan Sazeh Mehr Espadana - Bale Auto Publisher"""

from __future__ import annotations

import base64
import io
import logging
import os
import random
import re
import sys
import xml.etree.ElementTree as ET

from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from html import unescape
from zoneinfo import ZoneInfo

import jdatetime
import requests
from PIL import Image


# =========================================================
# 1. CONFIGURATION
# =========================================================

COMPANY = "اسکان سازه مهر اسپادانا"
SLOGAN = "مهندسی رویای شما با ما"
EXPERIENCE = "۱۸ سال تجربه در صنعت ساختمان"

# -*- coding: utf-8 -*-
"""Eskan Sazeh Mehr Espadana - Bale Auto Publisher"""

from __future__ import annotations

import base64
import io
import logging
import os
import random
import re
import sys
import time
import xml.etree.ElementTree as ET

from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from html import unescape
from zoneinfo import ZoneInfo

import jdatetime
import requests
from PIL import Image


# =========================================================
# 1. CONFIGURATION
# =========================================================

COMPANY = "اسکان سازه مهر اسپادانا"
SLOGAN = "مهندسی رویای شما با ما"
EXPERIENCE = "۱۸ سال تجربه در صنعت ساختمان"

TIMEZONE = ZoneInfo("Asia/Tehran")

BALE_TOKEN = os.getenv("BALETOKEN", "").strip()
BALE_CHANNEL = os.getenv("BALE_CHANNEL_ID", "").strip()

DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()

TIMESTAMP_API_KEY = os.getenv("TIMESTAMP_API_KEY", "").strip()
TIMESTAMP_API_URL = "https://api.timestamp.ir/v1"

DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"
POST_SLOT = os.getenv("POST_SLOT", "").strip()

MAX_MEDIA_BYTES = 8 * 1024 * 1024
HTTP_TIMEOUT = 45

LOGO_FILE_ID = "1Wx09LQdyVYO-EYKIFREkbnsbP8qskmaC"

PROJECT_FOLDER_IDS = {
    "1sUkfx7S8PhoB3a77voAfUxGMqpySq8JH",
    "1tIxZxFZPXLbTTFjK2RyZyrQ2prQXAfw-",
    "1BXUHusfDPuE6HgiWjvHb-670yGNAjy2K",
    "1dkd14B8EWPplWZerZgD1wb3gn6QOeiH8",
    "1XcVgX3T2q-VaQsE4ux_QWVbM5x3uN2HH",
}

CONTACTS = (
    "09131027789 | 09120292287 | 02144438017\n"
    "eskansazemehrespadana@gmail.com"
)

HASHTAGS = (
    "#اسکان_سازه #اسکان_سازه_مهر_اسپادانا "
    "#مهندسی_عمران #ساختمان_سازی #مشارکت_در_ساخت "
    "#بازار_مسکن #املاک_تهران #معماری_داخلی "
    "#نظام_مهندسی #پیش_فروش_آپارتمان "
    "#ساخت_و_ساز #هوش_مصنوعی_در_ساختمان"
)

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "EskanSazehBaleBot/3.1 (eskansazemehrespadana@gmail.com)"
})

BALE_API = f"https://tapi.bale.ai/bot{BALE_TOKEN}"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# =========================================================
# 2. PUBLISHING SLOTS
# =========================================================

SLOTS = {
    8: ("morning", "صبح بخیر و شروع روز",
        "beautiful architecture sunrise modern building"),
    9: ("building_news", "اخبار روز صنعت ساختمان",
        "construction engineering urban development"),
    10: ("housing_market", "بازار مسکن تهران",
         "Tehran residential apartment buildings"),
    11: ("company_projects", "پروژه‌های اسکان سازه",
         "real construction project building site"),
    12: ("interior", "معماری داخلی و زیباسازی خانه",
         "interior architecture lighting material"),
    13: ("engineering_fun", "سرگرمی و طنز مهندسی",
         "architecture engineering illustration"),
    14: ("iran_world_news", "اخبار ایران و جهان",
         "modern city architecture skyline"),
    15: ("world_architecture", "معماری و مهندسی جهان",
         "iconic contemporary architecture"),
    16: ("blueprint", "آموزش نقشه‌خوانی",
         "architectural blueprint structural drawing"),
    17: ("civil_technical", "آموزش تخصصی عمران",
         "reinforced concrete construction engineering"),
    18: ("company_ad", "معرفی خدمات اسکان سازه",
         "professional construction company building"),
    19: ("science", "تازه‌های علمی ساختمان",
         "sustainable construction technology"),
    20: ("property", "بازار املاک ایران",
         "residential real estate apartment villa"),
    21: ("property_law", "حقوق و قوانین معاملات ملک",
         "real estate contract house keys documents"),
}


# =========================================================
# 3. CONTENT BANK
# =========================================================

LESSONS = {
    "blueprint": [
        ("خواندن پلان معماری از کجا شروع می‌شود؟",
         "ابتدا عنوان و مقیاس نقشه را بررسی کنید؛ سپس محورها، اندازه‌گذاری، نام فضاها، ضخامت دیوارها و محل بازشوها را بخوانید. پلان را با نما و برش تطبیق دهید."),
        ("محورها در نقشه‌های سازه چه کاربردی دارند؟",
         "محورها شبکه مرجع جانمایی اجزای سازه هستند. محل ستون‌ها و تیرها نسبت به این محورها مشخص می‌شود. تطبیق نقشه معماری و سازه پیش از اجرا از دوباره‌کاری جلوگیری می‌کند."),
        ("تفاوت پلان، نما و برش",
         "پلان نمای افقی ساختمان در یک تراز مشخص است؛ نما ظاهر بیرونی را نشان می‌دهد و برش رابطه عمودی فضاها و اجزای ساختمان را مشخص می‌کند.")
    ],
    "civil_technical": [
        ("اهمیت پوشش بتن روی میلگرد",
         "پوشش بتن به حفاظت میلگرد در برابر عوامل محیطی کمک می‌کند. مقدار لازم باید بر اساس نقشه و ضوابط فنی پروژه کنترل شود."),
        ("عمل‌آوری بتن را جدی بگیریم",
         "حفظ رطوبت و شرایط دمایی مناسب پس از بتن‌ریزی به کسب مقاومت بتن کمک می‌کند. روش عمل‌آوری باید با مشخصات فنی پروژه هماهنگ باشد."),
        ("مسیر انتقال بار در ساختمان",
         "بارهای ثقلی معمولاً از دال به تیرها، سپس ستون‌ها، فونداسیون و در نهایت خاک منتقل می‌شوند.")
    ],
    "interior": [
        ("نورپردازی لایه‌ای در فضای داخلی",
         "نور عمومی، نور وظیفه‌ای و نور تأکیدی را ترکیب کنید. شدت و رنگ نور باید با کاربری فضا هماهنگ باشد."),
        ("انتخاب متریال؛ زیبایی همراه با دوام",
         "در انتخاب سنگ، سرامیک و پوشش‌ها علاوه بر ظاهر، مقاومت، جذب آب، قابلیت نظافت و شرایط نصب را بررسی کنید.")
    ],
    "engineering_fun": [
        ("معمای مهندسی",
         "اگر نقشه معماری و سازه در محل یک ستون تطابق نداشته باشند، آیا شروع اجرا درست است؟ خیر؛ مغایرت باید پیش از اجرا بررسی و رفع شود."),
        ("شوخی کارگاهی",
         "در کارگاه همه می‌گویند فقط پنج دقیقه کار دارد؛ مهندس می‌پرسد پنج دقیقه طبق برنامه زمان‌بندی یا طبق تجربه کارگاهی؟")
    ],
    "property_law": [
        ("پیش از امضای مبایعه‌نامه چه چیزهایی را بررسی کنیم؟",
         "هویت و اختیار امضاکنندگان، مشخصات ملک، مدارک مالکیت، مبلغ، شیوه پرداخت، زمان تحویل و تعهدات طرفین باید دقیق بررسی شوند."),
        ("قرارداد اجاره؛ بندهای مهم",
         "مدت اجاره، مبلغ ودیعه، اجاره‌بها، مشخصات ملک، مسئولیت تعمیرات، زمان تحویل و شرایط تخلیه باید روشن نوشته شوند."),
        ("مشارکت در ساخت؛ اهمیت پیوست‌های قرارداد",
         "آورده طرفین، سهم‌الشرکه، زمان‌بندی، مشخصات فنی، ضمانت اجرا، هزینه‌ها و شیوه حل اختلاف باید در قرارداد روشن باشند."),
        ("مسئولیت مشاور املاک در تنظیم قرارداد",
         "اطلاعات طرفین و ملک باید دقیق ثبت شود و مفاد توافق بدون ابهام منعکس شود. مقررات صنفی روز باید از منابع رسمی بررسی شوند.")
    ]
}


RSS_FEEDS = {
    "building_news": [
        "https://www.irna.ir/rss/tp/2",
        "https://www.isna.ir/rss"
    ],
    "iran_world_news": [
        "https://www.irna.ir/rss",
        "https://www.isna.ir/rss"
    ]
}


# =========================================================
# 4. DATE AND TIME
# =========================================================

def now_tehran():
    return datetime.now(TIMEZONE)


def jalali_today():
    return jdatetime.date.fromgregorian(
        date=now_tehran().date()
    )


def jalali_string():
    d = jalali_today()
    return f"{d.year:04d}/{d.month:02d}/{d.day:02d}"


def jalali_api_date(d=None):
    d = d or jalali_today()
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def active_slot():
    if POST_SLOT:
        return POST_SLOT

    hour = now_tehran().hour

    if hour not in SLOTS:
        raise RuntimeError(
            f"خارج از ساعات مجاز انتشار: {hour}:00"
        )

    return f"{hour:02d}"


def next_month(year, month):
    if month == 12:
        return year + 1, 1
    return year, month + 1


# =========================================================
# 5. GOOGLE DRIVE
# Keep the existing Apps Script actions.
# =========================================================

def drive_request(payload):
    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError("تنظیمات Google Drive موجود نیست.")

    data = dict(payload)
    data["key"] = DRIVE_KEY

    response = SESSION.post(
        DRIVE_URL,
        json=data,
        timeout=HTTP_TIMEOUT
    )
    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(
            f"Google Drive error: {result}"
        )

    return result


def get_drive_file(file_id):
    result = drive_request({
        "action": "get_file",
        "fileId": file_id
    })

    encoded = result.get("base64") or result.get("data")

    if not encoded:
        raise RuntimeError(
            f"فایل Drive دریافت نشد: {file_id}"
        )

    raw = base64.b64decode(encoded)

    if not raw:
        raise RuntimeError("فایل Drive خالی است.")

    return raw


def get_state():
    result = drive_request({"action": "get_state"})
    state = result.get("state")

    if not isinstance(state, dict):
        raise RuntimeError(
            "سابقه انتشار معتبر نیست؛ برای جلوگیری از تکرار متوقف شد."
        )

    state.setdefault("published", [])
    state.setdefault("records", [])

    return state


def save_state(state):
    drive_request({
        "action": "save_state",
        "state": state
    })


def drive_data():
    result = drive_request({"action": "get_data"})
    data = result.get("data", {})

    if not isinstance(data, dict):
        raise RuntimeError("ساختار اطلاعات Google Drive معتبر نیست.")

    return data


# =========================================================
# 6. TIMESTAMP OFFICIAL CALENDAR
# =========================================================

def timestamp_request(endpoint, params=None):
    if not TIMESTAMP_API_KEY:
        raise RuntimeError("TIMESTAMP_API_KEY تنظیم نشده است.")

    response = SESSION.get(
        f"{TIMESTAMP_API_URL}/{endpoint}",
        headers={
            "X-API-Key": TIMESTAMP_API_KEY,
            "Accept": "application/json"
        },
        params=params or {},
        timeout=HTTP_TIMEOUT
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("success"):
        raise RuntimeError(
            f"Timestamp API error: {result}"
        )

    return result


def fetch_calendar():
    today = jalali_today()
    date_text = jalali_api_date(today)

    daily_events = timestamp_request(
        "events", {"date": date_text}
    ).get("events", [])

    daily_holidays = timestamp_request(
        "holidays", {"date": date_text}
    ).get("events", [])

    # Fetch current and next month separately.
    # This avoids using the yearly endpoint, which may require a paid plan.
    next_year, next_month_number = next_month(
        today.year, today.month
    )

    current_month = timestamp_request(
        "events",
        {"year": today.year, "month": today.month}
    ).get("events", [])

    following_month = timestamp_request(
        "events",
        {"year": next_year, "month": next_month_number}
    ).get("events", [])

    logging.info(
        "Timestamp calendar loaded: today=%s current_month=%s next_month=%s",
        len(daily_events) + len(daily_holidays),
        len(current_month),
        len(following_month)
    )

    # Only today's events are eligible for today's post.
    combined = []
    seen = set()

    for event in daily_events + daily_holidays:
        title = str(event.get("title", "")).strip()
        if not title:
            continue

        key = (
            title,
            str(event.get("jalali_date", "")).replace("-", "/")
        )

        if key not in seen:
            seen.add(key)
            combined.append(event)

    return combined


def make_calendar_post(events):
    if not events:
        return None

    titles = []
    for event in events:
        title = str(event.get("title", "")).strip()
        if title and title not in titles:
            titles.append(title)

    if not titles:
        return None

    today = jalali_string()

    return {
        "id": f"calendar-{today}",
        "kind": "calendar",
        "title": "مناسبت‌های امروز | " + "، ".join(titles),
        "body": (
            f"امروز {today}، مناسبت‌های ثبت‌شده در تقویم:\n\n"
            + "\n".join(f"• {x}" for x in titles)
            + "\n\nاسکان سازه مهر اسپادانا این مناسبت‌ها را گرامی می‌دارد."
        ),
        "image_query": " ".join(titles[:3]),
        "source": "تقویم Timestamp | api.timestamp.ir"
    }


# =========================================================
# 7. TEXT AND IMAGE HELPERS
# =========================================================

def clean_html(value):
    value = re.sub(r"<[^>]+>", " ", unescape(value or ""))
    return re.sub(r"\s+", " ", value).strip()


def add_logo(media_bytes, logo_bytes):
    base = Image.open(io.BytesIO(media_bytes)).convert("RGB")
    logo = Image.open(io.BytesIO(logo_bytes)).convert("RGBA")

    logo.thumbnail(
        (
            max(120, int(base.width * 0.22)),
            max(80, int(base.height * 0.18))
        ),
        Image.Resampling.LANCZOS
    )

    margin = max(12, int(base.width * 0.02))
    padding = max(8, int(base.width * 0.012))

    panel = Image.new(
        "RGBA",
        (logo.width + padding * 2, logo.height + padding * 2),
        (255, 255, 255, 225)
    )

    panel.alpha_composite(logo, (padding, padding))

    rgba = base.convert("RGBA")
    rgba.alpha_composite(
        panel,
        (
            base.width - panel.width - margin,
            base.height - panel.height - margin
        )
    )

    output = io.BytesIO()
    rgba.convert("RGB").save(
        output, "JPEG", quality=90, optimize=True
    )

    result = output.getvalue()

    if len(result) > MAX_MEDIA_BYTES:
        raise RuntimeError("حجم تصویر نهایی بیش از حد مجاز است.")

    return result


def get_logo(data):
    logo_id = (
        (data.get("logo") or {}).get("id")
        or LOGO_FILE_ID
    )
    return get_drive_file(logo_id)


# =========================================================
# 8. WIKIMEDIA IMAGE SEARCH
# =========================================================

def commons_image(query):
    """Search Commons conservatively, with fewer requests and 429 backoff.

    License metadata is recorded but does not block selection, as requested.
    Relevance and basic image-quality checks remain enabled.
    """
    if not query or not str(query).strip():
        return None

    api_url = "https://commons.wikimedia.org/w/api.php"
    original = str(query).strip()
    normalized = original.lower()

    profiles = [
        (("موسیقی", "موسیقی ایرانی", "روز ملی موسیقی"),
         ["Persian music", "Iranian musical instruments", "tar setar santur"],
         ("music", "musical", "musician", "instrument", "concert", "orchestra",
          "performer", "traditional", "folk", "tar", "setar", "santur",
          "santoor", "ney", "kamancheh", "oud", "daf")),
        (("معماری", "معماری جهان"),
         ["Iranian architecture", "contemporary architecture building"],
         ("architecture", "architectural", "building", "design", "facade")),
        (("ساختمان", "ساخت و ساز", "عمران", "مهندسی"),
         ["civil engineering construction site", "building construction"],
         ("construction", "building", "engineering", "civil", "concrete", "structure", "site")),
        (("بتن", "میلگرد", "سازه بتنی"),
         ["reinforced concrete construction", "concrete structure engineering"],
         ("concrete", "reinforced", "cement", "rebar", "steel", "structure")),
        (("نقشه", "نقشه خوانی", "پلان"),
         ["architectural blueprint drawing", "structural engineering drawing"],
         ("blueprint", "drawing", "plan", "architectural", "structural")),
        (("نورپردازی", "دکوراسیون", "معماری داخلی"),
         ["interior architectural lighting design", "modern interior architecture"],
         ("interior", "lighting", "architecture", "design", "room")),
        (("مسکن", "املاک", "آپارتمان"),
         ["Iran residential apartment buildings", "modern residential architecture"],
         ("residential", "apartment", "housing", "building", "tehran", "iran")),
        (("صبح", "طلوع"),
         ["sunrise modern architecture building", "sunrise city skyline"],
         ("sunrise", "sun", "morning", "skyline", "building", "city")),
    ]

    search_queries = [original]
    relevance_terms = ()
    for persian_terms, queries, terms in profiles:
        if any(term in normalized for term in persian_terms):
            search_queries = queries
            relevance_terms = terms
            break
    search_queries = list(dict.fromkeys(search_queries))[:3]

    stats = {
        "search_requests": 0, "search_results": 0, "metadata_pages": 0,
        "api_errors": 0, "license_metadata_missing": 0, "size_rejected": 0,
        "irrelevant": 0, "accepted": 0, "rate_limit_retries": 0
    }
    candidates = []
    seen_urls = set()

    def request_json(params, label):
        """Retry transient Commons overload/rate-limit responses."""
        for attempt in range(3):
            try:
                response = SESSION.get(api_url, params=params, timeout=30)
                if response.status_code in (429, 500, 502, 503, 504):
                    if attempt < 2:
                        stats["rate_limit_retries"] += 1
                        retry_after = response.headers.get("Retry-After", "")
                        try:
                            delay = min(max(float(retry_after), 2), 15)
                        except (TypeError, ValueError):
                            delay = 2 ** (attempt + 1)
                        logging.warning(
                            "Wikimedia temporary HTTP %s for %s; retrying in %ss",
                            response.status_code, label, delay
                        )
                        time.sleep(delay)
                        continue
                response.raise_for_status()
                payload = response.json()
                error = payload.get("error")
                if error:
                    code = str(error.get("code", ""))
                    if code in ("cirrussearch-too-busy-error", "ratelimited", "maxlag") and attempt < 2:
                        stats["rate_limit_retries"] += 1
                        delay = 2 ** (attempt + 1)
                        logging.warning(
                            "Wikimedia temporarily busy for %s; retrying in %ss",
                            label, delay
                        )
                        time.sleep(delay)
                        continue
                    stats["api_errors"] += 1
                    logging.warning("Wikimedia API error for %s: %s", label, error)
                    return None
                return payload
            except requests.RequestException as exc:
                if attempt < 2 and getattr(exc.response, "status_code", None) in (429, 500, 502, 503, 504):
                    stats["rate_limit_retries"] += 1
                    delay = 2 ** (attempt + 1)
                    logging.warning("Wikimedia request failed for %s; retrying in %ss: %s", label, delay, exc)
                    time.sleep(delay)
                    continue
                stats["api_errors"] += 1
                logging.warning("Wikimedia request failed for %s: %s", label, exc)
                return None
            except (ValueError, TypeError) as exc:
                stats["api_errors"] += 1
                logging.warning("Invalid Wikimedia response for %s: %s", label, exc)
                return None
        return None

    for search_index, search_query in enumerate(search_queries):
        search_params = {
            "action": "query", "format": "json", "list": "search",
            "srsearch": search_query, "srnamespace": 6, "srlimit": 15
        }
        stats["search_requests"] += 1
        search_data = request_json(search_params, f"search '{search_query}'")
        if not search_data:
            continue

        search_results = search_data.get("query", {}).get("search", [])
        stats["search_results"] += len(search_results)
        pageids = [str(item.get("pageid")) for item in search_results if item.get("pageid")]
        if not pageids:
            continue

        # One metadata request per search phrase; keep the request volume low.
        metadata_params = {
            "action": "query", "format": "json",
            "pageids": "|".join(pageids[:50]),
            "prop": "imageinfo", "iiprop": "url|extmetadata"
        }
        metadata_data = request_json(metadata_params, f"metadata '{search_query}'")
        if not metadata_data:
            continue

        pages = metadata_data.get("query", {}).get("pages", {})
        for page in pages.values():
            stats["metadata_pages"] += 1
            title = page.get("title", "")
            infos = page.get("imageinfo") or []
            if not infos:
                continue

            info = infos[0]
            meta = info.get("extmetadata") or {}
            license_name = clean_html(
                (meta.get("LicenseShortName") or {}).get("value", "")
            ).lower()
            license_tokens = set(re.split(r"[^a-z0-9]+", license_name))

            # License status is recorded, not used as a selection filter.
            license_status = "مشخص نیست"
            if license_name:
                if "cc0" in license_tokens or ("public" in license_tokens and "domain" in license_tokens):
                    license_status = "دامنه عمومی / CC0"
                elif "nc" in license_tokens:
                    license_status = "غیرتجاری (استفاده تجاری نیازمند بررسی)"
                elif "nd" in license_tokens:
                    license_status = "بدون اجازه اقتباس (ND)"
                elif "cc" in license_tokens and "by" in license_tokens:
                    license_status = "Creative Commons (نیازمند رعایت شروط)"
                else:
                    license_status = f"ثبت‌شده: {license_name}"
            else:
                stats["license_metadata_missing"] += 1

            media_url = info.get("url", "")
            if not media_url or media_url in seen_urls:
                continue
            extension = media_url.lower().split("?")[0]
            if not extension.endswith((".jpg", ".jpeg", ".png", ".webp")):
                continue

            width = int(info.get("width") or 0)
            height = int(info.get("height") or 0)
            # Accept smaller genuine photos; download size and PIL validation
            # are still enforced by download_image().
            if width < 160 or height < 120:
                stats["size_rejected"] += 1
                continue

            description = clean_html((meta.get("ImageDescription") or {}).get("value", ""))
            object_name = clean_html((meta.get("ObjectName") or {}).get("value", ""))
            searchable_text = f"{title} {description} {object_name}".lower()
            relevance_score = sum(1 for term in relevance_terms if term in searchable_text)
            if relevance_terms and relevance_score == 0:
                stats["irrelevant"] += 1
                continue

            artist = clean_html((meta.get("Artist") or {}).get("value", ""))
            license_url = clean_html((meta.get("LicenseUrl") or {}).get("value", ""))
            page_url = "https://commons.wikimedia.org/wiki/" + requests.utils.quote(title.replace(" ", "_"))
            candidates.append({
                "url": media_url, "title": title, "license": license_name,
                "license_url": license_url, "artist": artist, "page": page_url,
                "width": width, "height": height, "relevance": relevance_score,
                "license_status": license_status
            })
            seen_urls.add(media_url)
            stats["accepted"] += 1

        # Stop after the first successful query that yields usable images.
        if candidates:
            break
        # Be polite to Commons and avoid triggering more rate limits.
        if search_index < len(search_queries) - 1:
            time.sleep(2)

    if not candidates:
        logging.warning(
            "No relevant Wikimedia image found for '%s'. Search diagnostics: %s",
            original, stats
        )
        return None

    candidates.sort(
        key=lambda item: (item["relevance"], item["width"] * item["height"]),
        reverse=True
    )
    best_score = candidates[0]["relevance"]
    best_candidates = [item for item in candidates if item["relevance"] == best_score][:10]
    selected = random.choice(best_candidates)
    logging.info(
        "Wikimedia image selected: %s | license_status=%s | relevance=%s | candidates=%s | diagnostics=%s",
        selected["title"], selected["license_status"], selected["relevance"],
        len(candidates), stats
    )
    return selected

def download_image(url):
    response = SESSION.get(url, timeout=HTTP_TIMEOUT)
    response.raise_for_status()

    if len(response.content) > MAX_MEDIA_BYTES:
        raise RuntimeError("حجم تصویر بیش از حد مجاز است.")

    Image.open(io.BytesIO(response.content)).verify()

    return response.content


# =========================================================
# 9. PROJECT IMAGE
# =========================================================

def project_image(data, state):
    used_ids = {
        str(record.get("media_id"))
        for record in state.get("records", [])
        if record.get("media_id")
    }

    candidates = []

    for item in data.get("mediaFiles", []) or []:
        if item.get("folderId") not in PROJECT_FOLDER_IDS:
            continue

        if not str(item.get("mimeType", "")).startswith("image/"):
            continue

        size = int(item.get("size") or 0)

        if not item.get("id") or size <= 0 or size > MAX_MEDIA_BYTES:
            continue

        candidates.append(item)

    unused = [
        x for x in candidates
        if str(x["id"]) not in used_ids
    ]

    if not unused:
        raise RuntimeError(
            "عکس جدید و استفاده‌نشده از پروژه شرکت موجود نیست."
        )

    unused.sort(
        key=lambda x: x.get("modifiedTime", ""),
        reverse=True
    )

    return unused[0]


# =========================================================
# 10. NEWS
# =========================================================

def rss_items(url):
    response = SESSION.get(url, timeout=25)
    response.raise_for_status()

    root = ET.fromstring(response.content)
    items = []

    for item in root.findall(".//item")[:20]:
        title = clean_html(item.findtext("title", ""))
        link = clean_html(item.findtext("link", ""))
        description = clean_html(
            item.findtext("description", "")
        )
        pub_date = clean_html(item.findtext("pubDate", ""))

        if not title or not link.startswith("http") or not pub_date:
            continue

        try:
            published = parsedate_to_datetime(pub_date)

            if published.tzinfo is None:
                published = published.replace(tzinfo=TIMEZONE)

            age = now_tehran() - published.astimezone(TIMEZONE)

            if age > timedelta(hours=48):
                continue

            if age < timedelta(hours=-3):
                continue

        except Exception:
            continue

        items.append({
            "title": title,
            "link": link,
            "description": description,
            "date": pub_date
        })

    return items


def current_news(category):
    for feed in RSS_FEEDS.get(category, []):
        try:
            items = rss_items(feed)

            if items:
                item = items[0]

                return {
                    "title": item["title"],
                    "body": (
                        item["description"][:600]
                        + f"\n\nتاریخ منبع: {item['date']}"
                        + f"\nمنبع: {item['link']}"
                    ),
                    "source": item["link"]
                }

        except Exception as exc:
            logging.warning("RSS error: %s", exc)

    return None


# =========================================================
# 11. CONTENT SELECTION
# =========================================================

def choose_content(slot_hour, data, events, state):
    kind, title, image_query = SLOTS[slot_hour]
    today = jalali_string()

    calendar = make_calendar_post(events)

    calendar_already_posted = any(
        str(x).startswith(f"{today}-CALENDAR-")
        for x in state.get("published", [])
    )

    if calendar and not calendar_already_posted:
        calendar["state_key"] = (
            f"{today}-CALENDAR-{calendar['id']}"
        )
        return calendar

    if kind in ("building_news", "iran_world_news"):
        news = current_news(kind)

        if not news:
            raise RuntimeError(
                "خبر تازه و قابل استناد پیدا نشد."
            )

        return {
            "id": f"{kind}-{today}-{slot_hour}",
            "kind": kind,
            **news,
            "image_query": image_query
        }

    if kind == "company_projects":
        return {
            "id": f"company-project-{today}",
            "kind": kind,
            "title": "گزارش تصویری از پروژه‌های اسکان سازه",
            "body": (
                "تصاویر واقعی و ثبت‌شده از فعالیت‌ها و مراحل "
                "اجرایی پروژه‌های شرکت."
            ),
            "project_media": True
        }

    if kind == "company_ad":
        return {
            "id": f"company-ad-{today}",
            "kind": kind,
            "title": "اسکان سازه مهر اسپادانا | خدمات مهندسی",
            "body": (
                f"{EXPERIENCE}\n"
                "طراحی، مهندسی، اجرا و مدیریت پروژه‌های ساختمانی.\n\n"
                f"{CONTACTS}"
            ),
            "image_query": image_query
        }

    if kind == "morning":
        return {
            "id": f"morning-{today}",
            "kind": kind,
            "title": "صبح بخیر؛ روزی پربار و ایمن",
            "body": (
                "روز تازه فرصتی برای ساختن بهتر، دقیق‌تر و ایمن‌تر است. "
                "برای همه فعالان صنعت ساختمان روزی سرشار از آرامش "
                "و پیشرفت آرزو می‌کنیم."
            ),
            "image_query": image_query
        }

    if kind in LESSONS:
        bank = LESSONS[kind]
        index = (jalali_today().day + slot_hour) % len(bank)

        return {
            "id": f"{kind}-{today}-{slot_hour}",
            "kind": kind,
            "title": bank[index][0],
            "body": bank[index][1],
            "image_query": image_query
        }

    if kind in ("housing_market", "property"):
        key = (
            "marketUpdates"
            if kind == "housing_market"
            else "propertyUpdates"
        )

        valid = [
            x for x in (data.get(key) or [])
            if x.get("date") == today
            and x.get("source")
            and x.get("body")
        ]

        if not valid:
            raise RuntimeError(
                "داده تاریخ‌دار و معتبر بازار موجود نیست؛ "
                "قیمت ساختگی منتشر نمی‌شود."
            )

        item = valid[0]

        return {
            "id": f"{kind}-{today}",
            "kind": kind,
            "title": item.get("title", title),
            "body": (
                item["body"]
                + f"\n\nمنبع: {item['source']} | تاریخ: {item['date']}"
            ),
            "image_query": image_query
        }

    if kind == "world_architecture":
        return {
            "id": f"architecture-{today}",
            "kind": kind,
            "title": "نگاهی به معماری معاصر جهان",
            "body": (
                "در بررسی یک اثر معماری، عملکرد، اقلیم، سازه، "
                "مصالح، مصرف انرژی و تجربه کاربران را نیز "
                "در کنار فرم ظاهری بررسی کنیم."
            ),
            "image_query": image_query
        }

    if kind == "science":
        return {
            "id": f"science-{today}",
            "kind": kind,
            "title": "ساخت‌وساز پایدار",
            "body": (
                "کاهش مصرف انرژی، انتخاب مصالح بادوام، مدیریت "
                "پسماند و طراحی متناسب با اقلیم از موضوعات "
                "مهم ساخت‌وساز پایدار هستند."
            ),
            "image_query": image_query
        }

    raise RuntimeError(
        f"محتوای تعریف‌نشده برای ساعت {slot_hour}"
    )


# =========================================================
# 12. MEDIA SELECTION
# =========================================================

def get_media(post, data, state, logo_bytes):
    if post.get("project_media"):
        item = project_image(data, state)
        raw = get_drive_file(item["id"])

        return (
            add_logo(raw, logo_bytes),
            "تصویر: آرشیو واقعی پروژه‌های اسکان سازه",
            item["id"]
        )

    found = commons_image(
        post.get("image_query", "")
    )

    if not found:
        raise RuntimeError(
            "تصویر مرتبط پیدا نشد؛ انتشار بدون تصویر ممنوع است. "
            "گزارش جست‌وجوی Wikimedia را در لاگ بررسی کنید."
        )

    raw = download_image(found["url"])
    branded = add_logo(raw, logo_bytes)

    credit = (
        f"منبع تصویر: Wikimedia Commons\n"
        f"عنوان اثر: {found['title']}\n"
        f"وضعیت مجوز: {found.get('license_status', 'مشخص نیست')}\n"
        f"اطلاعات مجوز ثبت‌شده: {found.get('license') or 'در صفحه اثر مشخص نشده'}\n"
        f"لینک مجوز: {found.get('license_url') or 'ثبت نشده'}\n"
        f"صفحه اثر: {found['page']}"
    )

    if found.get("artist"):
        credit += f"\nپدیدآورنده: {found['artist']}"

    return branded, credit, None


# =========================================================
# 13. CAPTION AND BALE
# =========================================================

def caption(post, credit):
    parts = [
        f"🏗 {post['title']}",
        (post.get("body") or "").strip(),
        (post.get("source") or "").strip(),
        credit,
        SLOGAN,
        HASHTAGS
    ]

    result = "\n\n".join(x for x in parts if x)

    if len(result) > 950:
        raise RuntimeError(
            "کپشن بیش از حد مجاز است؛ انتشار متوقف شد."
        )

    return result


def send_photo(photo, text):
    if not photo or not text:
        raise RuntimeError(
            "انتشار بدون تصویر یا کپشن مجاز نیست."
        )

    if DRY_RUN:
        logging.info("DRY_RUN فعال است؛ ارسال واقعی انجام نشد.")
        return {"dry_run": True}

    response = SESSION.post(
        f"{BALE_API}/sendPhoto",
        data={
            "chat_id": BALE_CHANNEL,
            "caption": text
        },
        files={
            "photo": ("eskan-post.jpg", photo, "image/jpeg")
        },
        timeout=90
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(
            f"ارسال به بله ناموفق بود: {result}"
        )

    return result


# =========================================================
# 14. PUBLICATION HISTORY
# =========================================================

def record_success(state, post, slot_text, result, media_id=None):
    today = jalali_string()

    if post.get("kind") == "calendar":
        key = post.get("state_key") or (
            f"{today}-CALENDAR-{post['id']}"
        )
    else:
        key = f"{today}-{slot_text}-{post['id']}"

    state.setdefault("published", []).append(key)

    state.setdefault("records", []).append({
        "key": key,
        "post_id": post["id"],
        "title": post["title"],
        "date": today,
        "slot": slot_text,
        "kind": post.get("kind"),
        "media_id": media_id,
        "published_at": now_tehran().isoformat(),
        "message_id": (
            (result.get("result") or {}).get("message_id")
            if isinstance(result, dict)
            else None
        )
    })

    state["published"] = state["published"][-500:]
    state["records"] = state["records"][-500:]

    save_state(state)


# =========================================================
# 15. MAIN
# =========================================================

def main():
    logging.info(
        "Starting %s | date=%s",
        COMPANY,
        jalali_string()
    )

    if not BALE_TOKEN or not BALE_CHANNEL:
        raise RuntimeError(
            "BALETOKEN یا BALE_CHANNEL_ID تنظیم نشده است."
        )

    if not TIMESTAMP_API_KEY:
        raise RuntimeError(
            "TIMESTAMP_API_KEY تنظیم نشده است."
        )

    slot_text = active_slot()

    if slot_text.upper().startswith("TEST"):
        requested = os.getenv(
            "TEST_CONTENT_SLOT", ""
        ).strip()

        if requested.isdigit() and int(requested) in SLOTS:
            slot_hour = int(requested)
        else:
            current_hour = now_tehran().hour
            slot_hour = min(
                SLOTS,
                key=lambda h: abs(h - current_hour)
            )
    else:
        if not slot_text.isdigit():
            raise RuntimeError("POST_SLOT نامعتبر است.")

        slot_hour = int(slot_text)

        if slot_hour not in SLOTS:
            raise RuntimeError("ساعت انتشار باید بین 08 تا 21 باشد.")

    state = get_state()
    data = drive_data()

    today = jalali_string()
    slot_prefix = f"{today}-{slot_text}-"

    if any(
        str(x).startswith(slot_prefix)
        for x in state.get("published", [])
    ):
        logging.info("این نوبت قبلاً منتشر شده است.")
        return

    # Load official events.
    events = fetch_calendar()

    # Select content; today's calendar event has priority once per day.
    post = choose_content(
        slot_hour,
        data,
        events,
        state
    )

    if (
        post.get("kind") == "calendar"
        and post.get("state_key") in state.get("published", [])
    ):
        logging.info("مناسبت امروز قبلاً منتشر شده است.")
        return

    logo = get_logo(data)

    photo, credit, media_id = get_media(
        post,
        data,
        state,
        logo
    )

    text = caption(post, credit)

    result = send_photo(photo, text)

    if not DRY_RUN:
        record_success(
            state,
            post,
            slot_text,
            result,
            media_id
        )

    logging.info(
        "Publication completed: %s",
        post["title"]
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logging.exception(
            "Publication stopped safely: %s",
            exc
        )
        sys.exit(1)

TIMEZONE = ZoneInfo("Asia/Tehran")

BALE_TOKEN = os.getenv("BALETOKEN", "").strip()
BALE_CHANNEL = os.getenv("BALE_CHANNEL_ID", "").strip()

DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()

TIMESTAMP_API_KEY = os.getenv("TIMESTAMP_API_KEY", "").strip()
TIMESTAMP_API_URL = "https://api.timestamp.ir/v1"

DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"
POST_SLOT = os.getenv("POST_SLOT", "").strip()

MAX_MEDIA_BYTES = 8 * 1024 * 1024
HTTP_TIMEOUT = 45

LOGO_FILE_ID = "1Wx09LQdyVYO-EYKIFREkbnsbP8qskmaC"

PROJECT_FOLDER_IDS = {
    "1sUkfx7S8PhoB3a77voAfUxGMqpySq8JH",
    "1tIxZxFZPXLbTTFjK2RyZyrQ2prQXAfw-",
    "1BXUHusfDPuE6HgiWjvHb-670yGNAjy2K",
    "1dkd14B8EWPplWZerZgD1wb3gn6QOeiH8",
    "1XcVgX3T2q-VaQsE4ux_QWVbM5x3uN2HH",
}

CONTACTS = (
    "09131027789 | 09120292287 | 02144438017\n"
    "eskansazemehrespadana@gmail.com"
)

HASHTAGS = (
    "#اسکان_سازه #اسکان_سازه_مهر_اسپادانا "
    "#مهندسی_عمران #ساختمان_سازی #مشارکت_در_ساخت "
    "#بازار_مسکن #املاک_تهران #معماری_داخلی "
    "#نظام_مهندسی #پیش_فروش_آپارتمان "
    "#ساخت_و_ساز #هوش_مصنوعی_در_ساختمان"
)

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "EskanSazehBaleBot/3.0"
})

BALE_API = f"https://tapi.bale.ai/bot{BALE_TOKEN}"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# =========================================================
# 2. PUBLISHING SLOTS
# =========================================================

SLOTS = {
    8: ("morning", "صبح بخیر و شروع روز",
        "beautiful architecture sunrise modern building"),
    9: ("building_news", "اخبار روز صنعت ساختمان",
        "construction engineering urban development"),
    10: ("housing_market", "بازار مسکن تهران",
         "Tehran residential apartment buildings"),
    11: ("company_projects", "پروژه‌های اسکان سازه",
         "real construction project building site"),
    12: ("interior", "معماری داخلی و زیباسازی خانه",
         "interior architecture lighting material"),
    13: ("engineering_fun", "سرگرمی و طنز مهندسی",
         "architecture engineering illustration"),
    14: ("iran_world_news", "اخبار ایران و جهان",
         "modern city architecture skyline"),
    15: ("world_architecture", "معماری و مهندسی جهان",
         "iconic contemporary architecture"),
    16: ("blueprint", "آموزش نقشه‌خوانی",
         "architectural blueprint structural drawing"),
    17: ("civil_technical", "آموزش تخصصی عمران",
         "reinforced concrete construction engineering"),
    18: ("company_ad", "معرفی خدمات اسکان سازه",
         "professional construction company building"),
    19: ("science", "تازه‌های علمی ساختمان",
         "sustainable construction technology"),
    20: ("property", "بازار املاک ایران",
         "residential real estate apartment villa"),
    21: ("property_law", "حقوق و قوانین معاملات ملک",
         "real estate contract house keys documents"),
}


# =========================================================
# 3. CONTENT BANK
# =========================================================

LESSONS = {
    "blueprint": [
        ("خواندن پلان معماری از کجا شروع می‌شود؟",
         "ابتدا عنوان و مقیاس نقشه را بررسی کنید؛ سپس محورها، اندازه‌گذاری، نام فضاها، ضخامت دیوارها و محل بازشوها را بخوانید. پلان را با نما و برش تطبیق دهید."),
        ("محورها در نقشه‌های سازه چه کاربردی دارند؟",
         "محورها شبکه مرجع جانمایی اجزای سازه هستند. محل ستون‌ها و تیرها نسبت به این محورها مشخص می‌شود. تطبیق نقشه معماری و سازه پیش از اجرا از دوباره‌کاری جلوگیری می‌کند."),
        ("تفاوت پلان، نما و برش",
         "پلان نمای افقی ساختمان در یک تراز مشخص است؛ نما ظاهر بیرونی را نشان می‌دهد و برش رابطه عمودی فضاها و اجزای ساختمان را مشخص می‌کند.")
    ],
    "civil_technical": [
        ("اهمیت پوشش بتن روی میلگرد",
         "پوشش بتن به حفاظت میلگرد در برابر عوامل محیطی کمک می‌کند. مقدار لازم باید بر اساس نقشه و ضوابط فنی پروژه کنترل شود."),
        ("عمل‌آوری بتن را جدی بگیریم",
         "حفظ رطوبت و شرایط دمایی مناسب پس از بتن‌ریزی به کسب مقاومت بتن کمک می‌کند. روش عمل‌آوری باید با مشخصات فنی پروژه هماهنگ باشد."),
        ("مسیر انتقال بار در ساختمان",
         "بارهای ثقلی معمولاً از دال به تیرها، سپس ستون‌ها، فونداسیون و در نهایت خاک منتقل می‌شوند.")
    ],
    "interior": [
        ("نورپردازی لایه‌ای در فضای داخلی",
         "نور عمومی، نور وظیفه‌ای و نور تأکیدی را ترکیب کنید. شدت و رنگ نور باید با کاربری فضا هماهنگ باشد."),
        ("انتخاب متریال؛ زیبایی همراه با دوام",
         "در انتخاب سنگ، سرامیک و پوشش‌ها علاوه بر ظاهر، مقاومت، جذب آب، قابلیت نظافت و شرایط نصب را بررسی کنید.")
    ],
    "engineering_fun": [
        ("معمای مهندسی",
         "اگر نقشه معماری و سازه در محل یک ستون تطابق نداشته باشند، آیا شروع اجرا درست است؟ خیر؛ مغایرت باید پیش از اجرا بررسی و رفع شود."),
        ("شوخی کارگاهی",
         "در کارگاه همه می‌گویند فقط پنج دقیقه کار دارد؛ مهندس می‌پرسد پنج دقیقه طبق برنامه زمان‌بندی یا طبق تجربه کارگاهی؟")
    ],
    "property_law": [
        ("پیش از امضای مبایعه‌نامه چه چیزهایی را بررسی کنیم؟",
         "هویت و اختیار امضاکنندگان، مشخصات ملک، مدارک مالکیت، مبلغ، شیوه پرداخت، زمان تحویل و تعهدات طرفین باید دقیق بررسی شوند."),
        ("قرارداد اجاره؛ بندهای مهم",
         "مدت اجاره، مبلغ ودیعه، اجاره‌بها، مشخصات ملک، مسئولیت تعمیرات، زمان تحویل و شرایط تخلیه باید روشن نوشته شوند."),
        ("مشارکت در ساخت؛ اهمیت پیوست‌های قرارداد",
         "آورده طرفین، سهم‌الشرکه، زمان‌بندی، مشخصات فنی، ضمانت اجرا، هزینه‌ها و شیوه حل اختلاف باید در قرارداد روشن باشند."),
        ("مسئولیت مشاور املاک در تنظیم قرارداد",
         "اطلاعات طرفین و ملک باید دقیق ثبت شود و مفاد توافق بدون ابهام منعکس شود. مقررات صنفی روز باید از منابع رسمی بررسی شوند.")
    ]
}


RSS_FEEDS = {
    "building_news": [
        "https://www.irna.ir/rss/tp/2",
        "https://www.isna.ir/rss"
    ],
    "iran_world_news": [
        "https://www.irna.ir/rss",
        "https://www.isna.ir/rss"
    ]
}


# =========================================================
# 4. DATE AND TIME
# =========================================================

def now_tehran():
    return datetime.now(TIMEZONE)


def jalali_today():
    return jdatetime.date.fromgregorian(
        date=now_tehran().date()
    )


def jalali_string():
    d = jalali_today()
    return f"{d.year:04d}/{d.month:02d}/{d.day:02d}"


def jalali_api_date(d=None):
    d = d or jalali_today()
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def active_slot():
    if POST_SLOT:
        return POST_SLOT

    hour = now_tehran().hour

    if hour not in SLOTS:
        raise RuntimeError(
            f"خارج از ساعات مجاز انتشار: {hour}:00"
        )

    return f"{hour:02d}"


def next_month(year, month):
    if month == 12:
        return year + 1, 1
    return year, month + 1


# =========================================================
# 5. GOOGLE DRIVE
# Keep the existing Apps Script actions.
# =========================================================

def drive_request(payload):
    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError("تنظیمات Google Drive موجود نیست.")

    data = dict(payload)
    data["key"] = DRIVE_KEY

    response = SESSION.post(
        DRIVE_URL,
        json=data,
        timeout=HTTP_TIMEOUT
    )
    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(
            f"Google Drive error: {result}"
        )

    return result


def get_drive_file(file_id):
    result = drive_request({
        "action": "get_file",
        "fileId": file_id
    })

    encoded = result.get("base64") or result.get("data")

    if not encoded:
        raise RuntimeError(
            f"فایل Drive دریافت نشد: {file_id}"
        )

    raw = base64.b64decode(encoded)

    if not raw:
        raise RuntimeError("فایل Drive خالی است.")

    return raw


def get_state():
    result = drive_request({"action": "get_state"})
    state = result.get("state")

    if not isinstance(state, dict):
        raise RuntimeError(
            "سابقه انتشار معتبر نیست؛ برای جلوگیری از تکرار متوقف شد."
        )

    state.setdefault("published", [])
    state.setdefault("records", [])

    return state


def save_state(state):
    drive_request({
        "action": "save_state",
        "state": state
    })


def drive_data():
    result = drive_request({"action": "get_data"})
    data = result.get("data", {})

    if not isinstance(data, dict):
        raise RuntimeError("ساختار اطلاعات Google Drive معتبر نیست.")

    return data


# =========================================================
# 6. TIMESTAMP OFFICIAL CALENDAR
# =========================================================

def timestamp_request(endpoint, params=None):
    if not TIMESTAMP_API_KEY:
        raise RuntimeError("TIMESTAMP_API_KEY تنظیم نشده است.")

    response = SESSION.get(
        f"{TIMESTAMP_API_URL}/{endpoint}",
        headers={
            "X-API-Key": TIMESTAMP_API_KEY,
            "Accept": "application/json"
        },
        params=params or {},
        timeout=HTTP_TIMEOUT
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("success"):
        raise RuntimeError(
            f"Timestamp API error: {result}"
        )

    return result


def fetch_calendar():
    today = jalali_today()
    date_text = jalali_api_date(today)

    daily_events = timestamp_request(
        "events", {"date": date_text}
    ).get("events", [])

    daily_holidays = timestamp_request(
        "holidays", {"date": date_text}
    ).get("events", [])

    # Fetch current and next month separately.
    # This avoids using the yearly endpoint, which may require a paid plan.
    next_year, next_month_number = next_month(
        today.year, today.month
    )

    current_month = timestamp_request(
        "events",
        {"year": today.year, "month": today.month}
    ).get("events", [])

    following_month = timestamp_request(
        "events",
        {"year": next_year, "month": next_month_number}
    ).get("events", [])

    logging.info(
        "Timestamp calendar loaded: today=%s current_month=%s next_month=%s",
        len(daily_events) + len(daily_holidays),
        len(current_month),
        len(following_month)
    )

    # Only today's events are eligible for today's post.
    combined = []
    seen = set()

    for event in daily_events + daily_holidays:
        title = str(event.get("title", "")).strip()
        if not title:
            continue

        key = (
            title,
            str(event.get("jalali_date", "")).replace("-", "/")
        )

        if key not in seen:
            seen.add(key)
            combined.append(event)

    return combined


def make_calendar_post(events):
    if not events:
        return None

    titles = []
    for event in events:
        title = str(event.get("title", "")).strip()
        if title and title not in titles:
            titles.append(title)

    if not titles:
        return None

    today = jalali_string()

    return {
        "id": f"calendar-{today}",
        "kind": "calendar",
        "title": "مناسبت‌های امروز | " + "، ".join(titles),
        "body": (
            f"امروز {today}، مناسبت‌های ثبت‌شده در تقویم:\n\n"
            + "\n".join(f"• {x}" for x in titles)
            + "\n\nاسکان سازه مهر اسپادانا این مناسبت‌ها را گرامی می‌دارد."
        ),
        "image_query": " ".join(titles[:3]),
        "source": "تقویم Timestamp | api.timestamp.ir"
    }


# =========================================================
# 7. TEXT AND IMAGE HELPERS
# =========================================================

def clean_html(value):
    value = re.sub(r"<[^>]+>", " ", unescape(value or ""))
    return re.sub(r"\s+", " ", value).strip()


def add_logo(media_bytes, logo_bytes):
    base = Image.open(io.BytesIO(media_bytes)).convert("RGB")
    logo = Image.open(io.BytesIO(logo_bytes)).convert("RGBA")

    logo.thumbnail(
        (
            max(120, int(base.width * 0.22)),
            max(80, int(base.height * 0.18))
        ),
        Image.Resampling.LANCZOS
    )

    margin = max(12, int(base.width * 0.02))
    padding = max(8, int(base.width * 0.012))

    panel = Image.new(
        "RGBA",
        (logo.width + padding * 2, logo.height + padding * 2),
        (255, 255, 255, 225)
    )

    panel.alpha_composite(logo, (padding, padding))

    rgba = base.convert("RGBA")
    rgba.alpha_composite(
        panel,
        (
            base.width - panel.width - margin,
            base.height - panel.height - margin
        )
    )

    output = io.BytesIO()
    rgba.convert("RGB").save(
        output, "JPEG", quality=90, optimize=True
    )

    result = output.getvalue()

    if len(result) > MAX_MEDIA_BYTES:
        raise RuntimeError("حجم تصویر نهایی بیش از حد مجاز است.")

    return result


def get_logo(data):
    logo_id = (
        (data.get("logo") or {}).get("id")
        or LOGO_FILE_ID
    )
    return get_drive_file(logo_id)


# =========================================================
# 8. WIKIMEDIA IMAGE SEARCH
# =========================================================

def commons_image(query):
    """Find a relevant Wikimedia Commons image with a reusable license.

    Uses the Commons list=search endpoint first, then fetches image metadata
    by pageid. This is more reliable than combining generator=search with
    imageinfo in one request. Search failures are logged explicitly.
    """
    if not query or not str(query).strip():
        return None

    api_url = "https://commons.wikimedia.org/w/api.php"
    original = str(query).strip()
    normalized = original.lower()

    profiles = [
        (("موسیقی", "موسیقی ایرانی", "روز ملی موسیقی"),
         [
             "Persian music", "Iranian music", "Persian musical instruments",
             "Iranian traditional musicians", "Persian traditional music concert",
             "tar instrument", "setar instrument", "santur instrument",
             "daf instrument", "ney instrument", "kamancheh instrument",
             "traditional Persian musicians"
         ],
         ("music", "musical", "musician", "instrument", "concert", "orchestra",
          "performer", "traditional", "folk", "tar", "setar", "santur",
          "santoor", "ney", "kamancheh", "oud", "daf", "persian", "iranian")),
        (("معماری", "معماری جهان"),
         ["Iranian architecture", "contemporary architecture building",
          "modern architectural design"],
         ("architecture", "architectural", "building", "design", "facade")),
        (("ساختمان", "ساخت و ساز", "عمران", "مهندسی"),
         ["civil engineering construction site", "building construction",
          "structural engineering building"],
         ("construction", "building", "engineering", "civil", "concrete", "structure", "site")),
        (("بتن", "میلگرد", "سازه بتنی"),
         ["reinforced concrete construction", "concrete structure engineering",
          "reinforcing steel concrete"],
         ("concrete", "reinforced", "cement", "rebar", "steel", "structure")),
        (("نقشه", "نقشه خوانی", "پلان"),
         ["architectural blueprint drawing", "structural engineering drawing",
          "building floor plan"],
         ("blueprint", "drawing", "plan", "architectural", "structural")),
        (("نورپردازی", "دکوراسیون", "معماری داخلی"),
         ["interior architectural lighting design", "modern interior architecture",
          "interior design materials"],
         ("interior", "lighting", "architecture", "design", "room")),
        (("مسکن", "املاک", "آپارتمان"),
         ["Iran residential apartment buildings", "Tehran apartment buildings",
          "modern residential architecture"],
         ("residential", "apartment", "housing", "building", "tehran", "iran")),
        (("صبح", "طلوع"),
         ["sunrise modern architecture building", "sunrise city skyline"],
         ("sunrise", "sun", "morning", "skyline", "building", "city")),
    ]

    search_queries = []
    relevance_terms = ()
    for persian_terms, queries, terms in profiles:
        if any(term in normalized for term in persian_terms):
            search_queries.extend(queries)
            relevance_terms = terms
            break
    if not search_queries:
        search_queries = [original]

    search_queries = list(dict.fromkeys(search_queries))
    candidates = []
    seen_urls = set()
    stats = {
        "search_requests": 0, "search_results": 0, "metadata_pages": 0,
        "api_errors": 0, "license_rejected": 0, "size_rejected": 0,
        "irrelevant": 0, "accepted": 0
    }

    for search_query in search_queries:
        search_params = {
            "action": "query", "format": "json", "list": "search",
            "srsearch": search_query, "srnamespace": 6, "srlimit": 30
        }
        try:
            stats["search_requests"] += 1
            response = SESSION.get(api_url, params=search_params, timeout=30)
            response.raise_for_status()
            search_data = response.json()
            if search_data.get("error"):
                stats["api_errors"] += 1
                logging.warning("Wikimedia API search error for '%s': %s",
                                search_query, search_data["error"])
                continue
            search_results = search_data.get("query", {}).get("search", [])
            stats["search_results"] += len(search_results)
        except Exception as exc:
            stats["api_errors"] += 1
            logging.warning("Wikimedia search request failed for '%s': %s",
                            search_query, exc)
            continue

        pageids = [str(item.get("pageid")) for item in search_results if item.get("pageid")]
        if not pageids:
            continue

        for offset in range(0, len(pageids), 50):
            metadata_params = {
                "action": "query", "format": "json",
                "pageids": "|".join(pageids[offset:offset + 50]),
                "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 1600
            }
            try:
                response = SESSION.get(api_url, params=metadata_params, timeout=30)
                response.raise_for_status()
                metadata_data = response.json()
                if metadata_data.get("error"):
                    stats["api_errors"] += 1
                    logging.warning("Wikimedia image metadata error: %s", metadata_data["error"])
                    continue
                pages = metadata_data.get("query", {}).get("pages", {})
            except Exception as exc:
                stats["api_errors"] += 1
                logging.warning("Wikimedia metadata request failed: %s", exc)
                continue

            for page in pages.values():
                stats["metadata_pages"] += 1
                title = page.get("title", "")
                infos = page.get("imageinfo") or []
                if not infos:
                    continue
                info = infos[0]
                meta = info.get("extmetadata") or {}
                license_name = clean_html(
                    (meta.get("LicenseShortName") or {}).get("value", "")
                ).lower()
                license_tokens = set(re.split(r"[^a-z0-9]+", license_name))

                if "nc" in license_tokens or "nd" in license_tokens:
                    stats["license_rejected"] += 1
                    continue
                is_cc0 = "cc0" in license_tokens
                is_public_domain = "public" in license_tokens and "domain" in license_tokens
                is_cc_by = "cc" in license_tokens and "by" in license_tokens
                if not (is_cc0 or is_public_domain or is_cc_by):
                    stats["license_rejected"] += 1
                    continue

                media_url = info.get("url", "")
                if not media_url or media_url in seen_urls:
                    continue
                extension = media_url.lower().split("?")[0]
                if not extension.endswith((".jpg", ".jpeg", ".png", ".webp")):
                    continue

                width = int(info.get("width") or 0)
                height = int(info.get("height") or 0)
                if width < 300 or height < 200:
                    stats["size_rejected"] += 1
                    continue

                description = clean_html((meta.get("ImageDescription") or {}).get("value", ""))
                object_name = clean_html((meta.get("ObjectName") or {}).get("value", ""))
                searchable_text = f"{title} {description} {object_name}".lower()
                relevance_score = sum(1 for term in relevance_terms if term in searchable_text)
                if relevance_terms and relevance_score == 0:
                    stats["irrelevant"] += 1
                    continue

                artist = clean_html((meta.get("Artist") or {}).get("value", ""))
                license_url = clean_html((meta.get("LicenseUrl") or {}).get("value", ""))
                page_url = "https://commons.wikimedia.org/wiki/" + requests.utils.quote(title.replace(" ", "_"))
                candidates.append({
                    "url": media_url, "title": title, "license": license_name,
                    "license_url": license_url, "artist": artist, "page": page_url,
                    "width": width, "height": height, "relevance": relevance_score
                })
                seen_urls.add(media_url)
                stats["accepted"] += 1

    if not candidates:
        logging.warning(
            "No relevant reusable Wikimedia image for '%s'. Search diagnostics: %s",
            original, stats
        )
        return None

    candidates.sort(key=lambda item: (item["relevance"], item["width"] * item["height"]), reverse=True)
    best_score = candidates[0]["relevance"]
    best_candidates = [item for item in candidates if item["relevance"] == best_score][:10]
    selected = random.choice(best_candidates)
    logging.info(
        "Wikimedia image selected: %s | license=%s | relevance=%s | candidates=%s",
        selected["title"], selected["license"], selected["relevance"], len(candidates)
    )
    return selected

def download_image(url):
    response = SESSION.get(url, timeout=HTTP_TIMEOUT)
    response.raise_for_status()

    if len(response.content) > MAX_MEDIA_BYTES:
        raise RuntimeError("حجم تصویر بیش از حد مجاز است.")

    Image.open(io.BytesIO(response.content)).verify()

    return response.content


# =========================================================
# 9. PROJECT IMAGE
# =========================================================

def project_image(data, state):
    used_ids = {
        str(record.get("media_id"))
        for record in state.get("records", [])
        if record.get("media_id")
    }

    candidates = []

    for item in data.get("mediaFiles", []) or []:
        if item.get("folderId") not in PROJECT_FOLDER_IDS:
            continue

        if not str(item.get("mimeType", "")).startswith("image/"):
            continue

        size = int(item.get("size") or 0)

        if not item.get("id") or size <= 0 or size > MAX_MEDIA_BYTES:
            continue

        candidates.append(item)

    unused = [
        x for x in candidates
        if str(x["id"]) not in used_ids
    ]

    if not unused:
        raise RuntimeError(
            "عکس جدید و استفاده‌نشده از پروژه شرکت موجود نیست."
        )

    unused.sort(
        key=lambda x: x.get("modifiedTime", ""),
        reverse=True
    )

    return unused[0]


# =========================================================
# 10. NEWS
# =========================================================

def rss_items(url):
    response = SESSION.get(url, timeout=25)
    response.raise_for_status()

    root = ET.fromstring(response.content)
    items = []

    for item in root.findall(".//item")[:20]:
        title = clean_html(item.findtext("title", ""))
        link = clean_html(item.findtext("link", ""))
        description = clean_html(
            item.findtext("description", "")
        )
        pub_date = clean_html(item.findtext("pubDate", ""))

        if not title or not link.startswith("http") or not pub_date:
            continue

        try:
            published = parsedate_to_datetime(pub_date)

            if published.tzinfo is None:
                published = published.replace(tzinfo=TIMEZONE)

            age = now_tehran() - published.astimezone(TIMEZONE)

            if age > timedelta(hours=48):
                continue

            if age < timedelta(hours=-3):
                continue

        except Exception:
            continue

        items.append({
            "title": title,
            "link": link,
            "description": description,
            "date": pub_date
        })

    return items


def current_news(category):
    for feed in RSS_FEEDS.get(category, []):
        try:
            items = rss_items(feed)

            if items:
                item = items[0]

                return {
                    "title": item["title"],
                    "body": (
                        item["description"][:600]
                        + f"\n\nتاریخ منبع: {item['date']}"
                        + f"\nمنبع: {item['link']}"
                    ),
                    "source": item["link"]
                }

        except Exception as exc:
            logging.warning("RSS error: %s", exc)

    return None


# =========================================================
# 11. CONTENT SELECTION
# =========================================================

def choose_content(slot_hour, data, events, state):
    kind, title, image_query = SLOTS[slot_hour]
    today = jalali_string()

    calendar = make_calendar_post(events)

    calendar_already_posted = any(
        str(x).startswith(f"{today}-CALENDAR-")
        for x in state.get("published", [])
    )

    if calendar and not calendar_already_posted:
        calendar["state_key"] = (
            f"{today}-CALENDAR-{calendar['id']}"
        )
        return calendar

    if kind in ("building_news", "iran_world_news"):
        news = current_news(kind)

        if not news:
            raise RuntimeError(
                "خبر تازه و قابل استناد پیدا نشد."
            )

        return {
            "id": f"{kind}-{today}-{slot_hour}",
            "kind": kind,
            **news,
            "image_query": image_query
        }

    if kind == "company_projects":
        return {
            "id": f"company-project-{today}",
            "kind": kind,
            "title": "گزارش تصویری از پروژه‌های اسکان سازه",
            "body": (
                "تصاویر واقعی و ثبت‌شده از فعالیت‌ها و مراحل "
                "اجرایی پروژه‌های شرکت."
            ),
            "project_media": True
        }

    if kind == "company_ad":
        return {
            "id": f"company-ad-{today}",
            "kind": kind,
            "title": "اسکان سازه مهر اسپادانا | خدمات مهندسی",
            "body": (
                f"{EXPERIENCE}\n"
                "طراحی، مهندسی، اجرا و مدیریت پروژه‌های ساختمانی.\n\n"
                f"{CONTACTS}"
            ),
            "image_query": image_query
        }

    if kind == "morning":
        return {
            "id": f"morning-{today}",
            "kind": kind,
            "title": "صبح بخیر؛ روزی پربار و ایمن",
            "body": (
                "روز تازه فرصتی برای ساختن بهتر، دقیق‌تر و ایمن‌تر است. "
                "برای همه فعالان صنعت ساختمان روزی سرشار از آرامش "
                "و پیشرفت آرزو می‌کنیم."
            ),
            "image_query": image_query
        }

    if kind in LESSONS:
        bank = LESSONS[kind]
        index = (jalali_today().day + slot_hour) % len(bank)

        return {
            "id": f"{kind}-{today}-{slot_hour}",
            "kind": kind,
            "title": bank[index][0],
            "body": bank[index][1],
            "image_query": image_query
        }

    if kind in ("housing_market", "property"):
        key = (
            "marketUpdates"
            if kind == "housing_market"
            else "propertyUpdates"
        )

        valid = [
            x for x in (data.get(key) or [])
            if x.get("date") == today
            and x.get("source")
            and x.get("body")
        ]

        if not valid:
            raise RuntimeError(
                "داده تاریخ‌دار و معتبر بازار موجود نیست؛ "
                "قیمت ساختگی منتشر نمی‌شود."
            )

        item = valid[0]

        return {
            "id": f"{kind}-{today}",
            "kind": kind,
            "title": item.get("title", title),
            "body": (
                item["body"]
                + f"\n\nمنبع: {item['source']} | تاریخ: {item['date']}"
            ),
            "image_query": image_query
        }

    if kind == "world_architecture":
        return {
            "id": f"architecture-{today}",
            "kind": kind,
            "title": "نگاهی به معماری معاصر جهان",
            "body": (
                "در بررسی یک اثر معماری، عملکرد، اقلیم، سازه، "
                "مصالح، مصرف انرژی و تجربه کاربران را نیز "
                "در کنار فرم ظاهری بررسی کنیم."
            ),
            "image_query": image_query
        }

    if kind == "science":
        return {
            "id": f"science-{today}",
            "kind": kind,
            "title": "ساخت‌وساز پایدار",
            "body": (
                "کاهش مصرف انرژی، انتخاب مصالح بادوام، مدیریت "
                "پسماند و طراحی متناسب با اقلیم از موضوعات "
                "مهم ساخت‌وساز پایدار هستند."
            ),
            "image_query": image_query
        }

    raise RuntimeError(
        f"محتوای تعریف‌نشده برای ساعت {slot_hour}"
    )


# =========================================================
# 12. MEDIA SELECTION
# =========================================================

def get_media(post, data, state, logo_bytes):
    if post.get("project_media"):
        item = project_image(data, state)
        raw = get_drive_file(item["id"])

        return (
            add_logo(raw, logo_bytes),
            "تصویر: آرشیو واقعی پروژه‌های اسکان سازه",
            item["id"]
        )

    found = commons_image(
        post.get("image_query", "")
    )

    if not found:
        raise RuntimeError(
            "تصویر مرتبط با مجوز قابل‌قبول پیدا نشد؛ "
            "انتشار بدون تصویر ممنوع است."
        )

    raw = download_image(found["url"])
    branded = add_logo(raw, logo_bytes)

    credit = (
        f"منبع تصویر: Wikimedia Commons\n"
        f"عنوان اثر: {found['title']}\n"
        f"مجوز: {found['license']}\n"
        f"لینک مجوز: {found['license_url']}\n"
        f"صفحه اثر: {found['page']}"
    )

    if found.get("artist"):
        credit += f"\nپدیدآورنده: {found['artist']}"

    return branded, credit, None


# =========================================================
# 13. CAPTION AND BALE
# =========================================================

def caption(post, credit):
    parts = [
        f"🏗 {post['title']}",
        (post.get("body") or "").strip(),
        (post.get("source") or "").strip(),
        credit,
        SLOGAN,
        HASHTAGS
    ]

    result = "\n\n".join(x for x in parts if x)

    if len(result) > 950:
        raise RuntimeError(
            "کپشن بیش از حد مجاز است؛ انتشار متوقف شد."
        )

    return result


def send_photo(photo, text):
    if not photo or not text:
        raise RuntimeError(
            "انتشار بدون تصویر یا کپشن مجاز نیست."
        )

    if DRY_RUN:
        logging.info("DRY_RUN فعال است؛ ارسال واقعی انجام نشد.")
        return {"dry_run": True}

    response = SESSION.post(
        f"{BALE_API}/sendPhoto",
        data={
            "chat_id": BALE_CHANNEL,
            "caption": text
        },
        files={
            "photo": ("eskan-post.jpg", photo, "image/jpeg")
        },
        timeout=90
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(
            f"ارسال به بله ناموفق بود: {result}"
        )

    return result


# =========================================================
# 14. PUBLICATION HISTORY
# =========================================================

def record_success(state, post, slot_text, result, media_id=None):
    today = jalali_string()

    if post.get("kind") == "calendar":
        key = post.get("state_key") or (
            f"{today}-CALENDAR-{post['id']}"
        )
    else:
        key = f"{today}-{slot_text}-{post['id']}"

    state.setdefault("published", []).append(key)

    state.setdefault("records", []).append({
        "key": key,
        "post_id": post["id"],
        "title": post["title"],
        "date": today,
        "slot": slot_text,
        "kind": post.get("kind"),
        "media_id": media_id,
        "published_at": now_tehran().isoformat(),
        "message_id": (
            (result.get("result") or {}).get("message_id")
            if isinstance(result, dict)
            else None
        )
    })

    state["published"] = state["published"][-500:]
    state["records"] = state["records"][-500:]

    save_state(state)


# =========================================================
# 15. MAIN
# =========================================================

def main():
    logging.info(
        "Starting %s | date=%s",
        COMPANY,
        jalali_string()
    )

    if not BALE_TOKEN or not BALE_CHANNEL:
        raise RuntimeError(
            "BALETOKEN یا BALE_CHANNEL_ID تنظیم نشده است."
        )

    if not TIMESTAMP_API_KEY:
        raise RuntimeError(
            "TIMESTAMP_API_KEY تنظیم نشده است."
        )

    slot_text = active_slot()

    if slot_text.upper().startswith("TEST"):
        requested = os.getenv(
            "TEST_CONTENT_SLOT", ""
        ).strip()

        if requested.isdigit() and int(requested) in SLOTS:
            slot_hour = int(requested)
        else:
            current_hour = now_tehran().hour
            slot_hour = min(
                SLOTS,
                key=lambda h: abs(h - current_hour)
            )
    else:
        if not slot_text.isdigit():
            raise RuntimeError("POST_SLOT نامعتبر است.")

        slot_hour = int(slot_text)

        if slot_hour not in SLOTS:
            raise RuntimeError("ساعت انتشار باید بین 08 تا 21 باشد.")

    state = get_state()
    data = drive_data()

    today = jalali_string()
    slot_prefix = f"{today}-{slot_text}-"

    if any(
        str(x).startswith(slot_prefix)
        for x in state.get("published", [])
    ):
        logging.info("این نوبت قبلاً منتشر شده است.")
        return

    # Load official events.
    events = fetch_calendar()

    # Select content; today's calendar event has priority once per day.
    post = choose_content(
        slot_hour,
        data,
        events,
        state
    )

    if (
        post.get("kind") == "calendar"
        and post.get("state_key") in state.get("published", [])
    ):
        logging.info("مناسبت امروز قبلاً منتشر شده است.")
        return

    logo = get_logo(data)

    photo, credit, media_id = get_media(
        post,
        data,
        state,
        logo
    )

    text = caption(post, credit)

    result = send_photo(photo, text)

    if not DRY_RUN:
        record_success(
            state,
            post,
            slot_text,
            result,
            media_id
        )

    logging.info(
        "Publication completed: %s",
        post["title"]
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logging.exception(
            "Publication stopped safely: %s",
            exc
        )
        sys.exit(1)
