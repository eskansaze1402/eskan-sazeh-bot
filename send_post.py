
# -*- coding: utf-8 -*-
"""
Eskan Sazeh Mehr Espadana - Bale Auto Publisher
Python 3.11
"""

from __future__ import annotations

import base64
import io
import json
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
# 1. SETTINGS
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

HEADERS = {
    "User-Agent": (
        "EskanSazehBaleBot/3.0 "
        "(contact: eskansazemehrespadana@gmail.com)"
    )
}

SESSION = requests.Session()
SESSION.headers.update(HEADERS)

BALE_API = f"https://tapi.bale.ai/bot{BALE_TOKEN}"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# =========================================================
# 2. PUBLISHING SCHEDULE
# =========================================================

SLOTS = {
    8: ("morning", "صبح بخیر و شروع روز",
        "architecture sunrise building"),

    9: ("building_news", "اخبار روز صنعت ساختمان",
        "construction engineering"),

    10: ("housing_market", "بازار مسکن تهران",
         "Tehran apartment buildings"),

    11: ("company_projects", "پروژه‌های شرکت",
         "construction project"),

    12: ("interior", "معماری داخلی و زیباسازی خانه",
         "interior architecture"),

    13: ("engineering_fun", "سرگرمی و طنز مهندسی",
         "engineering illustration"),

    14: ("iran_world_news", "اخبار ایران و جهان",
         "modern city architecture"),

    15: ("world_architecture", "معماری جهان",
         "iconic architecture"),

    16: ("blueprint", "آموزش نقشه‌خوانی",
         "architectural blueprint"),

    17: ("civil_technical", "آموزش تخصصی عمران",
         "reinforced concrete construction"),

    18: ("company_ad", "معرفی خدمات شرکت",
         "construction company"),

    19: ("science", "تازه‌های علمی ساختمان",
         "sustainable construction technology"),

    20: ("property", "بازار املاک ایران",
         "residential real estate"),

    21: ("property_law", "حقوق و قوانین معاملات ملک",
         "real estate contract"),
}


# =========================================================
# 3. CONTENT BANK
# =========================================================

LESSON_BANK = {
    "blueprint": [
        (
            "خواندن پلان معماری از کجا شروع می‌شود؟",
            "ابتدا عنوان و مقیاس نقشه را بررسی کنید؛ سپس "
            "محورها، اندازه‌گذاری، نام فضاها، ضخامت دیوارها "
            "و محل بازشوها را بخوانید. در ادامه پلان را با "
            "نما و برش تطبیق دهید."
        ),
        (
            "محورها در نقشه‌های سازه چه کاربردی دارند؟",
            "محورها شبکه مرجع جانمایی اجزای سازه هستند. "
            "محل ستون‌ها و تیرها نسبت به این محورها مشخص "
            "می‌شود. تطبیق نقشه معماری و سازه پیش از اجرا "
            "از دوباره‌کاری جلوگیری می‌کند."
        ),
        (
            "تفاوت پلان، نما و برش",
            "پلان نمای افقی ساختمان در یک تراز مشخص است؛ "
            "نما ظاهر بیرونی ساختمان را نشان می‌دهد و برش "
            "رابطه عمودی فضاها و اجزای ساختمان را مشخص می‌کند."
        ),
    ],

    "civil_technical": [
        (
            "اهمیت پوشش بتن روی میلگرد",
            "پوشش بتن به حفاظت میلگرد در برابر عوامل محیطی "
            "و عملکرد مناسب عضو کمک می‌کند. مقدار لازم باید "
            "بر اساس نقشه و ضوابط فنی پروژه کنترل شود."
        ),
        (
            "عمل‌آوری بتن را جدی بگیریم",
            "حفظ رطوبت و شرایط دمایی مناسب پس از بتن‌ریزی "
            "به کسب مقاومت بتن کمک می‌کند. روش عمل‌آوری باید "
            "با مشخصات فنی پروژه هماهنگ باشد."
        ),
        (
            "مسیر انتقال بار در ساختمان",
            "بارهای ثقلی معمولاً از دال به تیرها، سپس ستون‌ها "
            "و دیوارهای باربر، فونداسیون و در نهایت خاک منتقل "
            "می‌شوند."
        ),
    ],

    "interior": [
        (
            "نورپردازی لایه‌ای در فضای داخلی",
            "برای ایجاد نور متعادل، نور عمومی، نور وظیفه‌ای "
            "و نور تأکیدی را ترکیب کنید. شدت و رنگ نور باید "
            "با کاربری فضا هماهنگ باشد."
        ),
        (
            "انتخاب متریال؛ زیبایی همراه با دوام",
            "در انتخاب سنگ، سرامیک و پوشش‌ها علاوه بر ظاهر، "
            "مقاومت، جذب آب، قابلیت نظافت و شرایط نصب را "
            "نیز بررسی کنید."
        ),
    ],

    "property_law": [
        (
            "پیش از امضای مبایعه‌نامه چه چیزهایی را بررسی کنیم؟",
            "هویت و اختیار امضاکنندگان، مشخصات ملک، مدارک "
            "مالکیت، مبلغ، شیوه پرداخت، زمان تحویل و تعهدات "
            "طرفین باید دقیق بررسی شوند."
        ),
        (
            "قرارداد اجاره؛ بندهای مهم",
            "مدت اجاره، مبلغ ودیعه، اجاره‌بها، مشخصات ملک، "
            "مسئولیت تعمیرات، زمان تحویل و شرایط تخلیه باید "
            "روشن و بدون ابهام نوشته شوند."
        ),
        (
            "مشارکت در ساخت؛ اهمیت پیوست‌های قرارداد",
            "آورده طرفین، سهم‌الشرکه، زمان‌بندی، مشخصات فنی، "
            "هزینه‌ها، ضمانت اجرا و شیوه حل اختلاف باید "
            "در قرارداد روشن باشند."
        ),
        (
            "مسئولیت مشاور املاک در تنظیم قرارداد",
            "اطلاعات طرفین و ملک باید دقیق ثبت شود و مفاد "
            "توافق بدون ابهام منعکس شود. مقررات صنفی روز "
            "باید از منابع رسمی بررسی شوند."
        ),
    ],

    "engineering_fun": [
        (
            "معمای مهندسی",
            "اگر نقشه معماری و سازه در محل یک ستون تطابق "
            "نداشته باشند، آیا شروع اجرا درست است؟ خیر؛ "
            "مغایرت باید پیش از اجرا بررسی و رفع شود."
        ),
        (
            "شوخی کارگاهی",
            "در کارگاه همه می‌گویند فقط پنج دقیقه کار دارد؛ "
            "مهندس می‌پرسد پنج دقیقه طبق برنامه زمان‌بندی "
            "یا طبق تجربه کارگاهی؟"
        ),
    ],
}


RSS_FEEDS = {
    "building_news": [
        "https://www.irna.ir/rss/tp/2",
        "https://www.isna.ir/rss",
    ],
    "iran_world_news": [
        "https://www.irna.ir/rss",
        "https://www.isna.ir/rss",
    ],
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


def jalali_api_date(date_obj=None):
    d = date_obj or jalali_today()
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def active_slot():
    if POST_SLOT:
        return POST_SLOT

    hour = now_tehran().hour

    if hour not in SLOTS:
        raise RuntimeError(
            f"خارج از ساعات مجاز انتشار هستیم: {hour}:00"
        )

    return f"{hour:02d}"


def next_jalali_month(year, month):
    if month == 12:
        return year + 1, 1
    return year, month + 1


# =========================================================
# 5. GOOGLE DRIVE CONNECTION
# Keep the existing Apps Script action names.
# =========================================================

def drive_request(payload):
    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError(
            "تنظیمات Google Drive در Secrets موجود نیست."
        )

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
        raise RuntimeError("فایل دریافتی خالی است.")

    return raw


def get_state():
    result = drive_request({
        "action": "get_state"
    })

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
    result = drive_request({
        "action": "get_data"
    })

    data = result.get("data", {})

    if not isinstance(data, dict):
        raise RuntimeError("ساختار اطلاعات Drive معتبر نیست.")

    return data


# =========================================================
# 6. TIMESTAMP OFFICIAL CALENDAR API
# =========================================================

def timestamp_request(endpoint, params=None):
    if not TIMESTAMP_API_KEY:
        raise RuntimeError(
            "TIMESTAMP_API_KEY در GitHub Secrets موجود نیست."
        )

    response = SESSION.get(
        f"{TIMESTAMP_API_URL}/{endpoint}",
        headers={
            "X-API-Key": TIMESTAMP_API_KEY,
            "Accept": "application/json",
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


def fetch_timestamp_events_for_date(date_text):
    result = timestamp_request(
        "events",
        {"date": date_text}
    )

    return result.get("events", [])


def fetch_timestamp_holidays_for_date(date_text):
    result = timestamp_request(
        "holidays",
        {"date": date_text}
    )

    return result.get("events", [])


def fetch_timestamp_month(year, month):
    result = timestamp_request(
        "events",
        {
            "year": year,
            "month": month
        }
    )

    return result.get("events", [])


def fetch_calendar():
    today = jalali_today()
    date_text = jalali_api_date(today)

    # Daily events and holidays.
    daily_events = fetch_timestamp_events_for_date(date_text)
    daily_holidays = fetch_timestamp_holidays_for_date(date_text)

    # Current and next month are retrieved separately.
    # This is compatible with the monthly Free API endpoint.
    next_year, next_month = next_jalali_month(
        today.year,
        today.month
    )

    current_month_events = fetch_timestamp_month(
        today.year,
        today.month
    )

    next_month_events = fetch_timestamp_month(
        next_year,
        next_month
    )

    # Keep future month data available in this execution's memory.
    logging.info(
        "Timestamp calendar loaded: today=%s current_month=%s next_month=%s",
        len(daily_events) + len(daily_holidays),
        len(current_month_events),
        len(next_month_events)
    )

    combined = []
    seen = set()

    for event in daily_events + daily_holidays:
        title = str(event.get("title", "")).strip()
        event_date = str(event.get("jalali_date", "")).replace("-", "/")

        if not title:
            continue

        key = (title, event_date)

        if key in seen:
            continue

        seen.add(key)
        combined.append(event)

    return combined


# =========================================================
# 7. TEXT AND IMAGE HELPERS
# =========================================================

def clean_html(value):
    value = re.sub(
        r"<[^>]+>",
        " ",
        unescape(value or "")
    )

    return re.sub(r"\s+", " ", value).strip()


def add_logo(media_bytes, logo_bytes):
    base = Image.open(
        io.BytesIO(media_bytes)
    ).convert("RGB")

    logo = Image.open(
        io.BytesIO(logo_bytes)
    ).convert("RGBA")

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
        (
            logo.width + padding * 2,
            logo.height + padding * 2
        ),
        (255, 255, 255, 225)
    )

    panel.alpha_composite(
        logo,
        (padding, padding)
    )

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
        output,
        "JPEG",
        quality=90,
        optimize=True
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
# 8. WIKIMEDIA COMMONS - LICENSE CHECK
# =========================================================

def commons_image(query):
    if not query:
        return None

    url = "https://commons.wikimedia.org/w/api.php"

    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": 20,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata"
    }

    response = SESSION.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    pages = response.json().get(
        "query", {}
    ).get("pages", {})

    candidates = []

    for page in pages.values():
        title = page.get("title", "")

        infos = page.get("imageinfo") or []

        if not infos:
            continue

        info = infos[0]
        meta = info.get("extmetadata") or {}

        license_name = clean_html(
            (meta.get("LicenseShortName") or {}).get("value", "")
        ).lower()

        normalized = license_name.replace("-", " ")

        allowed = (
            "cc0",
            "public domain",
            "cc by",
        )

        if not any(x in normalized for x in allowed):
            continue

        if "nc" in normalized or "nd" in normalized:
            continue

        media_url = info.get("url", "")

        if not media_url.lower().split("?")[0].endswith(
            (".jpg", ".jpeg", ".png", ".webp")
        ):
            continue

        artist = clean_html(
            (meta.get("Artist") or {}).get("value", "")
        )

        page_url = (
            "https://commons.wikimedia.org/wiki/"
            + requests.utils.quote(title.replace(" ", "_"))
        )

        candidates.append({
            "url": media_url,
            "license": license_name,
            "artist": artist,
            "page": page_url,
            "title": title
        })

    return random.choice(candidates) if candidates else None


def download_image(url):
    response = SESSION.get(
        url,
        timeout=HTTP_TIMEOUT
    )

    response.raise_for_status()

    if len(response.content) > MAX_MEDIA_BYTES:
        raise RuntimeError("حجم تصویر بیش از حد مجاز است.")

    Image.open(
        io.BytesIO(response.content)
    ).verify()

    return response.content


# =========================================================
# 9. PROJECT MEDIA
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

        if not item.get("id"):
            continue

        if size <= 0 or size > MAX_MEDIA_BYTES:
            continue

        candidates.append(item)

    if not candidates:
        return None

    candidates.sort(
        key=lambda x: x.get("modifiedTime", ""),
        reverse=True
    )

    unused = [
        item for item in candidates
        if str(item["id"]) not in used_ids
    ]

    return unused[0] if unused else None


# =========================================================
# 10. NEWS
# =========================================================

def rss_items(url):
    response = SESSION.get(
        url,
        timeout=25
    )

    response.raise_for_status()

    root = ET.fromstring(response.content)

    items = []

    for item in root.findall(".//item")[:20]:
        title = clean_html(
            item.findtext("title", "")
        )

        link = clean_html(
            item.findtext("link", "")
        )

        description = clean_html(
            item.findtext("description", "")
        )

        pub_date = clean_html(
            item.findtext("pubDate", "")
        )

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

                body = (
                    f"{item['description'][:600]}\n\n"
                    f"تاریخ منبع: {item['date']}\n"
                    f"منبع: {item['link']}"
                )

                return {
                    "title": item["title"],
                    "body": body,
                    "source": item["link"]
                }

        except Exception as exc:
            logging.warning(
                "RSS error %s: %s",
                feed,
                exc
            )

    return None


# =========================================================
# 11. OFFICIAL CALENDAR POST
# =========================================================

def calendar_post(events):
    if not events:
        return None

    today = jalali_string()

    titles = []
    for event in events:
        title = str(event.get("title", "")).strip()

        if title and title not in titles:
            titles.append(title)

    if not titles:
        return None

    title_text = "مناسبت‌های امروز | " + "، ".join(titles)

    body = (
        f"امروز {today}، "
        "این مناسبت‌ها در تقویم ثبت شده‌اند:\n\n"
        + "\n".join(f"• {x}" for x in titles)
        + "\n\n"
        "اسکان سازه مهر اسپادانا این روز را گرامی می‌دارد."
    )

    # Search for an image specifically related to the event.
    image_query = " ".join(titles[:3])

    return {
        "id": "calendar-" + today,
        "title": title_text,
        "body": body,
        "image_query": image_query,
        "kind": "calendar",
        "source": "تقویم رسمی Timestamp"
    }


# =========================================================
# 12. CONTENT SELECTION
# =========================================================

def today_day_index():
    return jalali_today().day


def choose_content(slot_num, data, events, state):
    kind, title, image_query = SLOTS[slot_num]
    today = jalali_string()

    # Calendar post has priority, but only once per day.
    calendar = calendar_post(events)

    if calendar:
        already_posted = any(
            str(x).startswith(f"{today}-CALENDAR-")
            for x in state.get("published", [])
        )

        if not already_posted:
            calendar["state_key"] = f"{today}-CALENDAR-{calendar['id']}"
            return calendar

    if kind in ("building_news", "iran_world_news"):
        news = current_news(kind)

        if not news:
            raise RuntimeError(
                "خبر تازه و قابل استناد پیدا نشد؛ انتشار متوقف شد."
            )

        return {
            "id": f"{kind}-{today}-{slot_num}",
            **news,
            "image_query": image_query,
            "kind": kind
        }

    if kind == "company_projects":
        return {
            "id": f"company-project-{today}",
            "title": "گزارش تصویری از پروژه‌های اسکان سازه",
            "body": (
                "تصاویر واقعی و ثبت‌شده از فعالیت‌ها و مراحل "
                "اجرایی پروژه‌های شرکت اسکان سازه مهر اسپادانا."
            ),
            "project_media": True,
            "image_query": image_query,
            "kind": kind
        }

    if kind == "company_ad":
        return {
            "id": f"company-ad-{today}",
            "title": "اسکان سازه مهر اسپادانا | خدمات مهندسی",
            "body": (
                f"{EXPERIENCE}\n"
                "طراحی، مهندسی، اجرا و مدیریت پروژه‌های ساختمانی.\n\n"
                f"{CONTACTS}"
            ),
            "image_query": image_query,
            "kind": kind
        }

    if kind == "morning":
        return {
            "id": f"morning-{today}",
            "title": "صبح بخیر؛ روزی پربار و ایمن",
            "body": (
                "روز تازه فرصتی برای ساختن بهتر، دقیق‌تر و ایمن‌تر است. "
                "برای همه فعالان صنعت ساختمان، روزی سرشار از آرامش "
                "و پیشرفت آرزو می‌کنیم."
            ),
            "image_query": image_query,
            "kind": kind
        }

    if kind in LESSON_BANK:
        bank = LESSON_BANK[kind]

        item = bank[
            (today_day_index() + slot_num) % len(bank)
        ]

        return {
            "id": f"{kind}-{today}-{slot_num}",
            "title": item[0],
            "body": item[1],
            "image_query": image_query,
            "kind": kind
        }

    if kind == "housing_market":
        valid = [
            x for x in (data.get("marketUpdates") or [])
            if x.get("date") == today
            and x.get("source")
            and x.get("body")
        ]

        if not valid:
            raise RuntimeError(
                "داده معتبر و تاریخ‌دار بازار مسکن موجود نیست."
            )

        item = valid[0]

        return {
            "id": f"market-{today}",
            "title": item.get("title", "گزارش بازار مسکن تهران"),
            "body": (
                item["body"]
                + f"\n\nمنبع: {item['source']} | تاریخ: {item['date']}"
            ),
            "image_query": image_query,
            "kind": kind
        }

    if kind == "property":
        valid = [
            x for x in (data.get("propertyUpdates") or [])
            if x.get("date") == today
            and x.get("source")
            and x.get("body")
        ]

        if not valid:
            raise RuntimeError(
                "داده معتبر بازار املاک موجود نیست؛ قیمت ساختگی منتشر نمی‌شود."
            )

        item = valid[0]

        return {
            "id": f"property-{today}",
            "title": item.get("title", "گزارش بازار املاک ایران"),
            "body": (
                item["body"]
                + f"\n\nمنبع: {item['source']} | تاریخ: {item['date']}"
            ),
            "image_query": image_query,
            "kind": kind
        }

    if kind == "world_architecture":
        return {
            "id": f"architecture-{today}",
            "title": "نگاهی به معماری معاصر جهان",
            "body": (
                "در بررسی یک اثر معماری، عملکرد، اقلیم، سازه، "
                "مصالح، مصرف انرژی و تجربه کاربران را نیز "
                "در کنار فرم ظاهری بررسی کنیم."
            ),
            "image_query": image_query,
            "kind": kind
        }

    if kind == "science":
        return {
            "id": f"science-{today}",
            "title": "ساخت‌وساز پایدار؛ از طراحی تا بهره‌برداری",
            "body": (
                "کاهش مصرف انرژی، انتخاب مصالح بادوام، مدیریت "
                "پسماند و طراحی متناسب با اقلیم می‌توانند "
                "اثر زیست‌محیطی ساختمان را کاهش دهند."
            ),
            "image_query": image_query,
            "kind": kind
        }

    raise RuntimeError(
        f"محتوای تعریف‌نشده برای ساعت {slot_num}"
    )


# =========================================================
# 13. MEDIA SELECTION
# =========================================================

def get_media(post, data, state, logo_bytes):
    if post.get("image_file_id"):
        raw = get_drive_file(post["image_file_id"])

        return (
            add_logo(raw, logo_bytes),
            "رسانه: آرشیو شرکت",
            post["image_file_id"]
        )

    if post.get("project_media"):
        item = project_image(data, state)

        if not item:
            raise RuntimeError(
                "عکس جدید و استفاده‌نشده از پروژه شرکت موجود نیست."
            )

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
            "تصویر مرتبط با مجوز روشن پیدا نشد؛ انتشار متوقف شد."
        )

    raw = download_image(found["url"])
    branded = add_logo(raw, logo_bytes)

    credit = (
        f"منبع تصویر: Wikimedia Commons | "
        f"مجوز: {found['license']}\n"
        f"صفحه اثر: {found['page']}"
    )

    if found.get("artist"):
        credit += f"\nپدیدآورنده: {found['artist']}"

    return branded, credit, None


# =========================================================
# 14. CAPTION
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

    text = "\n\n".join(
        x for x in parts if x
    )

    if len(text) > 950:
        raise RuntimeError(
            "کپشن بیش از حد مجاز است؛ انتشار متوقف شد."
        )

    return text


# =========================================================
# 15. BALE PHOTO PUBLISHING
# =========================================================

def send_photo(photo, text):
    if not photo or not text:
        raise RuntimeError(
            "انتشار بدون تصویر یا کپشن مجاز نیست."
        )

    if DRY_RUN:
        logging.info(
            "DRY_RUN enabled. No real publication."
        )

        return {"dry_run": True}

    response = SESSION.post(
        f"{BALE_API}/sendPhoto",
        data={
            "chat_id": BALE_CHANNEL,
            "caption": text
        },
        files={
            "photo": (
                "eskan-post.jpg",
                photo,
                "image/jpeg"
            )
        },
        timeout=90
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(
            f"Bale publication failed: {result}"
        )

    return result


# =========================================================
# 16. SAVE PUBLICATION HISTORY
# =========================================================

def record_success(state, post, slot_text, result, media_id=None):
    today = jalali_string()

    if post.get("kind") == "calendar":
        key = post.get("state_key") or f"{today}-CALENDAR-{post['id']}"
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
# 17. MAIN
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
            "TEST_CONTENT_SLOT",
            ""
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
        slot_hour = int(slot_text)

        if slot_hour not in SLOTS:
            raise RuntimeError(
                "POST_SLOT باید ساعت 08 تا 21 باشد."
            )

    # Persistent state and company data.
    state = get_state()
    data = drive_data()

    today = jalali_string()

    slot_key_prefix = f"{today}-{slot_text}-"

    if any(
        str(x).startswith(slot_key_prefix)
        for x in state.get("published", [])
    ):
        logging.info(
            "This publishing slot has already been completed."
        )
        return

    # Load official calendar.
    events = fetch_calendar()

    # Select content.
    post = choose_content(
        slot_hour,
        data,
        events,
        state
    )

    # Check duplicate content.
    if post.get("kind") == "calendar":
        if post["state_key"] in state.get("published", []):
            logging.info("Today's calendar post already published.")
            return

    logo = get_logo(data)

    photo, credit, media_id = get_media(
        post,
        data,
        state,
        logo
    )

    text = caption(post, credit)

    result = send_photo(
        photo,
        text
    )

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
