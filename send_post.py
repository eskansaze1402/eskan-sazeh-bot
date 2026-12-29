# -*- coding: utf-8 -*-
"""Eskan Sazeh Bale publisher.

Safety rule: a post is never sent unless a relevant, usable image/video is
attached, the official company logo is applied, and the media source is
permitted for reuse. Missing/uncertain media means the slot is skipped.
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
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta
from html import unescape
from zoneinfo import ZoneInfo

import jdatetime
import requests
from PIL import Image, ImageOps

COMPANY = "اسکان سازه مهر اسپادانا"
SLOGAN = "مهندسی رویای شما با ما"
EXPERIENCE = "۱۸ سال تجربه در صنعت ساختمان"
TIMEZONE = ZoneInfo("Asia/Tehran")
BALE_TOKEN = os.getenv("BALETOKEN", "").strip()
BALE_CHANNEL = os.getenv("BALE_CHANNEL_ID", "").strip()
DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"
POST_SLOT = os.getenv("POST_SLOT", "").strip()
MAX_MEDIA_BYTES = 8 * 1024 * 1024
LOGO_FILE_ID = "1Wx09LQdyVYO-EYKIFREkbnsbP8qskmaC"
PROJECT_FOLDER_IDS = {
    "1sUkfx7S8PhoB3a77voAfUxGMqpySq8JH",
    "1tIxZxFZPXLbTTFjK2RyZyrQ2prQXAfw-",
    "1BXUHusfDPuE6HgiWjvHb-670yGNAjy2K",
    "1dkd14B8EWPplWZerZgD1wb3gn6QOeiH8",
    "1XcVgX3T2q-VaQsE4ux_QWVbM5x3uN2HH",
}
CONTACTS = "09131027789 | 09120292287 | 02144438017\neskansazemehrespadana@gmail.com"
HASHTAGS = (
    "#اسکان_سازه #اسکان_سازه_مهر_اسپادانا #مهندسی_عمران "
    "#ساختمان_سازی #مشارکت_در_ساخت #بازار_مسکن #املاک_تهران "
    "#معماری_داخلی #نظام_مهندسی #پیش_فروش_آپارتمان "
    "#ساخت_و_ساز #هوش_مصنوعی_در_ساختمان"
)
HEADERS = {"User-Agent": "EskanSazehBaleBot/2.0 (publisher; contact: eskansazemehrespadana@gmail.com)"}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)
BALE_API = f"https://tapi.bale.ai/bot{BALE_TOKEN}"

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

# 14 hourly editorial slots, Tehran local time. Each slot has a distinct editorial purpose.
SLOTS = {
    8: ("morning", "صبح بخیر و شروع روز", "beautiful architecture sunrise modern building"),
    9: ("building_news", "خبرهای روز صنعت ساختمان", "construction engineering urban development"),
    10: ("housing_market", "بازار مسکن تهران", "Tehran residential apartment buildings"),
    11: ("company_projects", "پروژه‌ها و فعالیت‌های اسکان سازه", "real construction project building site"),
    12: ("interior", "معماری داخلی و زیباسازی خانه", "interior architecture lighting material"),
    13: ("engineering_fun", "سرگرمی و طنز مهندسی", "architecture engineering illustration"),
    14: ("iran_world_news", "خبرهای مهم ایران و جهان", "modern city architecture skyline"),
    15: ("world_architecture", "معماری و مهندسی روز دنیا", "iconic contemporary architecture building"),
    16: ("blueprint", "آموزش نقشه‌خوانی و مهندسی عمران", "architectural blueprint structural drawing"),
    17: ("civil_technical", "آموزش تخصصی عمران و اجرا", "reinforced concrete construction engineering"),
    18: ("company_ad", "معرفی خدمات اسکان سازه", "professional construction company building project"),
    19: ("science", "تازه‌های علمی صنعت ساختمان", "innovative sustainable construction technology"),
    20: ("property", "بازار املاک ایران", "residential real estate apartment villa"),
    21: ("property_law", "حقوق و قوانین معاملات ملک", "real estate contract house keys documents"),
}

# Evergreen learning material is intentionally general. Legal posts avoid asserting
# current statutory details unless a verified official source is available.
LESSON_BANK = {
    "blueprint": [
        ("خواندن پلان معماری از کجا شروع می‌شود؟", "ابتدا عنوان و مقیاس نقشه را بررسی کنید؛ سپس محوربندی، اندازه‌گذاری کلی، نام فضاها، ضخامت دیوارها و محل بازشوها را بخوانید. در ادامه، پلان را با نما و برش تطبیق دهید. هیچ اندازه‌ای را صرفاً از روی تصویر تخمین نزنید؛ ملاک، اندازه‌گذاری و مدارک مصوب پروژه است."),
        ("محورها در نقشه‌های سازه چه کاربردی دارند؟", "محورها شبکه مرجع جانمایی اجزای سازه‌اند. محل ستون‌ها، تیرها و بسیاری از اندازه‌ها نسبت به محورهای افقی و عمودی مشخص می‌شود. تطبیق محورهای معماری و سازه پیش از اجرا، احتمال جابه‌جایی و دوباره‌کاری را کاهش می‌دهد."),
        ("پلان، نما و برش چه تفاوتی دارند؟", "پلان نمای افقی ساختمان در یک تراز مشخص است؛ نما ظاهر بیرونی را نشان می‌دهد و برش رابطه عمودی فضاها و اجزای ساختمان را آشکار می‌کند. برای درک درست پروژه باید این مدارک را کنار هم خواند."),
    ],
    "civil_technical": [
        ("پوشش بتن روی میلگرد چرا مهم است؟", "پوشش بتن به حفاظت میلگرد در برابر عوامل محیطی و ایجاد عملکرد مناسب عضو کمک می‌کند. مقدار لازم به شرایط محیطی، نوع عضو، ضوابط طراحی و مشخصات پروژه وابسته است؛ بنابراین عدد اجرایی باید از نقشه‌ها و مقررات معتبر همان پروژه کنترل شود."),
        ("عمل‌آوری بتن را جدی بگیریم", "پس از بتن‌ریزی، حفظ رطوبت و شرایط دمایی مناسب به پیشرفت هیدراتاسیون و کسب مقاومت کمک می‌کند. روش و مدت عمل‌آوری باید با نوع بتن، شرایط محیطی و مشخصات فنی پروژه هماهنگ باشد."),
        ("مسیر انتقال بار در ساختمان", "بارهای ثقلی معمولاً از دال به تیرها، سپس به ستون‌ها یا دیوارهای باربر، فونداسیون و در نهایت خاک منتقل می‌شوند. شناخت این مسیر برای فهم رفتار سازه و کنترل پیوستگی اجزای باربر ضروری است."),
    ],
    "interior": [
        ("نورپردازی لایه‌ای در فضای داخلی", "برای ایجاد نور متعادل، نور عمومی، نور وظیفه‌ای و نور تأکیدی را با هم ترکیب کنید. شدت و رنگ نور باید با کاربری فضا، رنگ سطوح و آسایش بصری هماهنگ باشد."),
        ("انتخاب متریال؛ زیبایی همراه با دوام", "در انتخاب سنگ، سرامیک، رنگ و پوشش‌ها فقط ظاهر را نبینید. مقاومت سایشی، جذب آب، قابلیت نظافت، شرایط نصب و تناسب متریال با محل استفاده نیز باید بررسی شود."),
    ],
    "property_law": [
        ("پیش از امضای مبایعه‌نامه چه چیزهایی را بررسی کنیم؟", "هویت و اختیار امضاکنندگان، مشخصات دقیق ملک، مدارک مالکیت، وضعیت بازداشت یا محدودیت‌های ثبتی، ثمن، شیوه پرداخت، زمان تحویل و تعهدات طرفین باید با دقت بررسی شوند. متن قرارداد باید با وضعیت واقعی ملک و مقررات روز تطبیق داده شود؛ این مطلب جایگزین بررسی حقوقی پرونده نیست."),
        ("کد رهگیری و ثبت معامله", "برای ثبت و پیگیری معامله، از مسیرها و سامانه‌های رسمی و فعال کشور استفاده کنید و صحت اطلاعات ثبت‌شده و مشخصات طرفین را کنترل کنید. الزامات اجرایی سامانه‌ها ممکن است تغییر کند؛ پیش از اقدام، آخرین دستورالعمل مرجع رسمی را بررسی کنید."),
        ("قرارداد اجاره؛ بندهایی که نباید مبهم بمانند", "مدت اجاره، مبلغ ودیعه و اجاره‌بها، زمان و شیوه پرداخت، مشخصات مورد اجاره، مسئولیت تعمیرات، نحوه تحویل و شرایط تخلیه باید روشن و بدون ابهام نوشته شوند. توافق‌ها و رسیدهای پرداخت را مستند نگه دارید."),
        ("مشارکت در ساخت؛ اهمیت پیوست‌های قرارداد", "مشخصات ملک، آورده هر طرف، سهم‌الشرکه، زمان‌بندی، مشخصات فنی، ضمانت اجرا، مسئولیت اخذ مجوزها، هزینه‌ها و شیوه حل اختلاف باید روشن باشد. قرارداد مشارکت را متناسب با وضعیت ثبتی و فنی ملک و با بررسی متخصص تنظیم کنید."),
        ("مسئولیت مشاور املاک در تنظیم قرارداد", "مشاور املاک باید اطلاعات طرفین و ملک را با دقت ثبت کند، مفاد توافق را شفاف منعکس کند و از درج مطالب خلاف واقع یا مبهم بپرهیزد. حدود تکالیف و مقررات صنفی را باید از قانون و دستورالعمل‌های رسمیِ به‌روز بررسی کرد."),
    ],
    "engineering_fun": [
        ("معمای جمعه مهندسی", "اگر نقشه معماری و سازه در محل یک ستون با هم تطابق نداشته باشند، آیا شروع اجرا راه‌حل مناسبی است؟ پاسخ مهندسی: خیر؛ مغایرت باید پیش از اجرا از مسیر طراحان و عوامل مسئول بررسی و رفع شود."),
        ("شوخی کارگاهی", "در کارگاه همه می‌گویند «فقط پنج دقیقه کار دارد»؛ مهندس ناظر می‌پرسد: پنج دقیقه طبق برنامه زمان‌بندی یا پنج دقیقه طبق تجربه کارگاهی؟ 😄"),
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
OFFICIAL_DOMAINS = ("gov.ir", "mrud.ir", "inbr.ir", "cbi.ir", "amar.org.ir", "irna.ir", "isna.ir")


def now_tehran():
    return datetime.now(TIMEZONE)


def jalali_today():
    return jdatetime.date.fromgregorian(date=now_tehran().date())


def jalali_string(dt=None):
    dt = dt or now_tehran()
    d = jdatetime.date.fromgregorian(date=dt.date())
    return f"{d.year:04d}/{d.month:02d}/{d.day:02d}"


def active_slot():
    if POST_SLOT:
        return POST_SLOT
    hour = now_tehran().hour
    if hour not in SLOTS:
        raise RuntimeError(f"خارج از ساعات مجاز انتشار هستیم: {hour}:00 تهران")
    return f"{hour:02d}"


def drive_request(payload):
    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError("اتصال Google Drive تنظیم نشده است؛ انتشار متوقف شد.")
    data = dict(payload)
    data["key"] = DRIVE_KEY
    response = SESSION.post(DRIVE_URL, json=data, timeout=45)
    response.raise_for_status()
    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(f"Google Drive پاسخ ناموفق داد: {result}")
    return result


def get_drive_file(file_id):
    result = drive_request({"action": "get_file", "fileId": file_id})
    encoded = result.get("base64") or result.get("data")
    if not encoded:
        raise RuntimeError(f"فایل Drive دریافت نشد: {file_id}")
    raw = base64.b64decode(encoded)
    if not raw:
        raise RuntimeError("فایل دریافتی خالی است.")
    return raw


def get_state():
    result = drive_request({"action": "get_state"})
    state = result.get("state")
    if not isinstance(state, dict):
        raise RuntimeError("ساختار سابقه انتشار معتبر نیست؛ برای جلوگیری از تکرار متوقف شد.")
    state.setdefault("published", [])
    state.setdefault("records", [])
    return state


def save_state(state):
    drive_request({"action": "save_state", "state": state})


def drive_data():
    return drive_request({"action": "get_data"}).get("data", {})


def file_meta(data, file_id):
    for item in data.get("mediaFiles", []) or []:
        if item.get("id") == file_id:
            return item
    return {}


def get_logo(data):
    logo = (data.get("logo") or {}).get("id") or LOGO_FILE_ID
    return get_drive_file(logo)


def clean_html(value):
    value = re.sub(r"<[^>]+>", " ", unescape(value or ""))
    return re.sub(r"\s+", " ", value).strip()


def add_logo(media_bytes, logo_bytes):
    base = Image.open(io.BytesIO(media_bytes)).convert("RGB")
    logo = Image.open(io.BytesIO(logo_bytes)).convert("RGBA")
    logo.thumbnail((max(120, int(base.width * .22)), max(80, int(base.height * .18))), Image.Resampling.LANCZOS)
    margin = max(12, int(base.width * .02))
    pad = max(8, int(base.width * .012))
    panel = Image.new("RGBA", (logo.width + pad * 2, logo.height + pad * 2), (255, 255, 255, 225))
    panel.alpha_composite(logo, (pad, pad))
    rgba = base.convert("RGBA")
    rgba.alpha_composite(panel, (base.width - panel.width - margin, base.height - panel.height - margin))
    out = io.BytesIO()
    rgba.convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    result = out.getvalue()
    if len(result) > MAX_MEDIA_BYTES:
        raise RuntimeError("تصویر نهایی از حد مجاز حجم بیشتر است.")
    return result


def relevant_terms(query):
    return [w.lower() for w in re.findall(r"[a-zA-Z]{4,}", query) if w.lower() not in {"with", "from", "about", "modern", "building"}]


def commons_image(query):
    """Return only Commons images with explicit reuse-friendly licenses and matching title."""
    url = "https://commons.wikimedia.org/w/api.php"
    params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": query,
              "gsrnamespace": 6, "gsrlimit": 20, "prop": "imageinfo", "iiprop": "url|extmetadata"}
    response = SESSION.get(url, params=params, timeout=30)
    response.raise_for_status()
    pages = response.json().get("query", {}).get("pages", {})
    terms = relevant_terms(query)
    candidates = []
    allowed = ("cc0", "public domain", "cc by", "cc-by")
    for page in pages.values():
        title = page.get("title", "")
        title_lower = title.lower()
        if terms and not any(term in title_lower for term in terms):
            continue
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        meta = info.get("extmetadata") or {}
        license_name = clean_html((meta.get("LicenseShortName") or {}).get("value", "")).lower()
        # Commercial use and logo overlay require avoiding NC and ND variants.
        if "nc" in license_name or "nd" in license_name or not any(x in license_name for x in allowed):
            continue
        media_url = info.get("url", "")
        if not media_url.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        artist = clean_html((meta.get("Artist") or {}).get("value", ""))
        attribution = clean_html((meta.get("Credit") or {}).get("value", ""))
        page_url = "https://commons.wikimedia.org/wiki/" + requests.utils.quote(title.replace(" ", "_"))
        candidates.append({"url": media_url, "license": license_name, "artist": artist or attribution,
                           "page": page_url, "title": title})
    return random.choice(candidates) if candidates else None


def download_image(url):
    response = SESSION.get(url, timeout=40)
    response.raise_for_status()
    if len(response.content) > MAX_MEDIA_BYTES:
        raise RuntimeError("رسانه اینترنتی بیش از حد مجاز حجم دارد.")
    # Verify that this is a decodable image, not an HTML page or invalid file.
    Image.open(io.BytesIO(response.content)).verify()
    return response.content


def project_image(data):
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
    if not candidates:
        return None
    candidates.sort(key=lambda x: x.get("modifiedTime", ""), reverse=True)
    # Avoid repeatedly using the same latest project image where possible.
    return candidates[0]


def rss_items(url):
    response = SESSION.get(url, timeout=25)
    response.raise_for_status()
    root = ET.fromstring(response.content)
    items = []
    for item in root.findall(".//item")[:20]:
        title = clean_html(item.findtext("title", ""))
        link = clean_html(item.findtext("link", ""))
        desc = clean_html(item.findtext("description", ""))
        pub = clean_html(item.findtext("pubDate", ""))
        if title and link.startswith("http"):
            # Reject undated or stale items: an old article must never be presented as today's news.
            if not pub:
                continue
            try:
                published = parsedate_to_datetime(pub)
                if published.tzinfo is None:
                    published = published.replace(tzinfo=TIMEZONE)
                if now_tehran() - published.astimezone(TIMEZONE) > timedelta(hours=48):
                    continue
                if published.astimezone(TIMEZONE) - now_tehran() > timedelta(hours=3):
                    continue
            except Exception:
                continue
            items.append({"title": title, "link": link, "description": desc, "date": pub, "feed": url})
    return items


def current_news(category):
    for feed in RSS_FEEDS.get(category, []):
        try:
            items = rss_items(feed)
            if items:
                item = items[0]
                # No fabricated date: show publisher's supplied date, or state it was not supplied.
                date_label = item["date"] or "تاریخ انتشار در فید درج نشده"
                body = f"{item['description'][:650]}\n\nتاریخ منبع: {date_label}\nمنبع: {item['link']}"
                return {"title": item["title"], "body": body, "source": item["link"]}
        except Exception as exc:
            logging.warning("RSS unavailable (%s): %s", feed, exc)
    return None


def official_calendar_posts(data, today):
    """Calendar entries must be supplied by a verified official calendar feed in Drive data.
    Expected: data['officialCalendar'] = [{date:'YYYY/MM/DD', title, body, source, imageFileId}].
    The bot will not invent holidays from memory.
    """
    entries = data.get("officialCalendar") or []
    result = []
    for entry in entries:
        if entry.get("date") == today and entry.get("title") and entry.get("source"):
            result.append(entry)
    return result


def choose_content(slot_num, data):
    kind, title, image_query = SLOTS[slot_num]
    today = jalali_string()
    calendar = official_calendar_posts(data, today)
    if calendar:
        event = calendar[0]
        return {"id": f"calendar-{today}-{re.sub(r'[^\w-]+','-',event['title'])[:35]}",
                "title": event["title"], "body": event.get("body", ""),
                "image_query": event.get("imageQuery") or image_query,
                "image_file_id": event.get("imageFileId"), "source": event["source"], "kind": "calendar"}

    if kind in ("building_news", "iran_world_news"):
        news = current_news(kind)
        if not news:
            raise RuntimeError("خبر تازه و قابل استناد از فیدهای تنظیم‌شده پیدا نشد؛ این نوبت منتشر نمی‌شود.")
        return {"id": f"{kind}-{today}-{slot_num}", **news, "image_query": image_query, "kind": kind}

    if kind == "company_projects":
        return {"id": f"company-project-{today}", "title": "گزارش تصویری از پروژه‌های اسکان سازه",
                "body": "در این بخش، تصاویر واقعی و ثبت‌شده از فعالیت‌ها و مراحل اجرایی پروژه‌های شرکت را با شما به اشتراک می‌گذاریم. توضیحات فنی هر پروژه باید بر اساس اطلاعات تأییدشده همان پروژه تکمیل شود.",
                "project_media": True, "image_query": image_query, "kind": kind}

    if kind == "company_ad":
        return {"id": f"company-services-{today}", "title": "اسکان سازه مهر اسپادانا | خدمات مهندسی و ساختمانی",
                "body": f"{EXPERIENCE}\nطراحی، مهندسی، اجرا و مدیریت پروژه‌های ساختمانی با نگاه فنی و برنامه‌ریزی دقیق.\n\n{CONTACTS}",
                "image_query": image_query, "kind": kind}

    bank = LESSON_BANK.get(kind)
    if bank:
        title_text, body_text = bank[(today_day_index(today) + slot_num) % len(bank)]
        return {"id": f"{kind}-{today}-{slot_num}", "title": title_text, "body": body_text,
                "image_query": image_query, "kind": kind}

    if kind == "morning":
        return {"id": f"morning-{today}", "title": "صبح بخیر؛ روزی پربار و ایمن",
                "body": "روز تازه فرصتی برای ساختن بهتر، دقیق‌تر و ایمن‌تر است. برای همه فعالان صنعت ساختمان، روزی سرشار از آرامش، خلاقیت و پیشرفت آرزو می‌کنیم.",
                "image_query": image_query, "kind": kind}
    if kind == "housing_market":
        # Never fabricate current prices. Market data is only accepted from a verified feed in Drive.
        market = (data.get("marketUpdates") or [])
        valid = [x for x in market if x.get("date") == today and x.get("source") and x.get("body")]
        if not valid:
            raise RuntimeError("داده روز بازار مسکن با تاریخ و منبع معتبر موجود نیست؛ از اعلام قیمت حدسی خودداری شد.")
        item = valid[0]
        return {"id": f"market-{today}", "title": item.get("title", "گزارش روز بازار مسکن"),
                "body": item["body"] + f"\n\nمنبع و تاریخ: {item['source']} | {item['date']}",
                "image_query": image_query, "kind": kind}
    if kind == "property":
        market = (data.get("propertyUpdates") or [])
        valid = [x for x in market if x.get("date") == today and x.get("source") and x.get("body")]
        if not valid:
            raise RuntimeError("گزارش روز املاک با تاریخ و منبع معتبر موجود نیست؛ آگهی یا قیمت ساختگی منتشر نمی‌شود.")
        item = valid[0]
        return {"id": f"property-{today}", "title": item.get("title", "گزارش بازار املاک"),
                "body": item["body"] + f"\n\nمنبع و تاریخ: {item['source']} | {item['date']}",
                "image_query": image_query, "kind": kind}
    if kind == "world_architecture":
        return {"id": f"architecture-{today}", "title": "نگاهی به معماری معاصر جهان",
                "body": "در بررسی یک اثر معماری، فقط فرم ظاهری را نبینیم؛ عملکرد، اقلیم، سازه، مصالح، مصرف انرژی و تجربه کاربران نیز بخشی از کیفیت طراحی هستند. برای معرفی نام معمار یا پروژه مشخص، منبع معتبر باید همراه مطلب ثبت شود.",
                "image_query": image_query, "kind": kind}
    if kind == "science":
        return {"id": f"science-{today}", "title": "ساخت‌وساز پایدار؛ از طراحی تا بهره‌برداری",
                "body": "کاهش مصرف انرژی، انتخاب مصالح بادوام، مدیریت پسماند و طراحی متناسب با اقلیم می‌توانند اثرات زیست‌محیطی ساختمان را کاهش دهند. ارزیابی هر فناوری باید بر پایه داده‌های فنی و شرایط واقعی پروژه انجام شود.",
                "image_query": image_query, "kind": kind}
    if kind == "engineering_fun":
        if jalali_today().weekday() == 4:
            p = random.choice(LESSON_BANK["engineering_fun"])
        else:
            p = LESSON_BANK["engineering_fun"][today_day_index(today) % len(LESSON_BANK["engineering_fun"])]
        return {"id": f"fun-{today}-{slot_num}", "title": p[0], "body": p[1], "image_query": image_query, "kind": kind}
    if kind == "property_law":
        p = LESSON_BANK["property_law"][(today_day_index(today) + slot_num) % len(LESSON_BANK["property_law"])]
        return {"id": f"property-law-{today}-{slot_num}", "title": p[0],
                "body": p[1] + "\n\nیادآوری: برای تصمیم یا اقدام حقوقی، متن قانون و آخرین اطلاعیه مرجع رسمی را بررسی کنید.",
                "image_query": image_query, "kind": kind}
    raise RuntimeError(f"نوع محتوای تعریف‌نشده: {kind}")


def today_day_index(date_text):
    try:
        return int(date_text[-2:])
    except Exception:
        return 0


def get_media(post, data, logo_bytes):
    if post.get("image_file_id"):
        raw = get_drive_file(post["image_file_id"])
        return add_logo(raw, logo_bytes), "رسانه: فایل ثبت‌شده در آرشیو شرکت"
    if post.get("project_media"):
        item = project_image(data)
        if not item:
            raise RuntimeError("عکس واقعی و قابل استفاده از پروژه‌های شرکت موجود نیست؛ نوبت متوقف شد.")
        raw = get_drive_file(item["id"])
        return add_logo(raw, logo_bytes), "تصویر: آرشیو واقعی پروژه‌های اسکان سازه"
    found = commons_image(post.get("image_query", ""))
    if not found:
        raise RuntimeError("تصویر مرتبط با مجوز روشن استفاده تجاری پیدا نشد؛ انتشار متوقف شد.")
    raw = download_image(found["url"])
    branded = add_logo(raw, logo_bytes)
    credit = f"منبع تصویر: Wikimedia Commons | مجوز: {found['license']}"
    if found.get("artist"):
        credit += f" | پدیدآورنده: {found['artist']}"
    credit += f"\nصفحه اثر: {found['page']}"
    return branded, credit


def caption(post, credit):
    body = (post.get("body") or "").strip()
    source = (post.get("source") or "").strip()
    parts = [f"🏗 {post['title']}", body, source, credit, SLOGAN, HASHTAGS]
    text = "\n\n".join(x for x in parts if x)
    # Bale caption length safety; do not silently cut off source/attribution.
    if len(text) > 950:
        raise RuntimeError("کپشن به‌همراه منبع و اعتبار رسانه بیش از حد مجاز است؛ انتشار متوقف شد.")
    return text


def send_photo(photo, text):
    if not photo or not text:
        raise RuntimeError("ارسال بدون تصویر یا کپشن مجاز نیست.")
    if DRY_RUN:
        logging.info("DRY_RUN: تصویر آماده شد؛ ارسال واقعی انجام نشد. Caption=%s", text)
        return {"dry_run": True}
    response = SESSION.post(f"{BALE_API}/sendPhoto", data={"chat_id": BALE_CHANNEL, "caption": text},
                            files={"photo": ("eskan-post.jpg", photo, "image/jpeg")}, timeout=90)
    response.raise_for_status()
    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(f"ارسال تصویر به بله ناموفق بود: {result}")
    return result


def record_success(state, post, slot_text, result):
    state.setdefault("published", []).append(f"{jalali_string()}-{slot_text}-{post['id']}")
    state.setdefault("records", []).append({"key": f"{jalali_string()}-{slot_text}-{post['id']}",
        "post_id": post["id"], "title": post["title"], "date": jalali_string(), "slot": slot_text,
        "published_at": now_tehran().isoformat(), "kind": post.get("kind"),
        "message_id": (result.get("result") or {}).get("message_id") if isinstance(result, dict) else None})
    state["published"] = state["published"][-500:]
    state["records"] = state["records"][-500:]
    save_state(state)


def main():
    logging.info("Starting %s | date=%s", COMPANY, jalali_string())
    if not BALE_TOKEN or not BALE_CHANNEL:
        raise RuntimeError("Secrets لازم موجود نیستند؛ نام توکن باید دقیقاً BALETOKEN باشد.")
    slot_text = active_slot()
    is_one_off_test = slot_text.upper().startswith("TEST")
    if is_one_off_test:
        # A manually dispatched one-off workflow may use TEST-ONE-HOUR.
        # It selects a nearby editorial category but keeps a unique state key.
        requested = os.getenv("TEST_CONTENT_SLOT", "").strip()
        if requested.isdigit() and int(requested) in SLOTS:
            slot_hour = int(requested)
        else:
            current_hour = now_tehran().hour
            slot_hour = min(SLOTS, key=lambda h: abs(h - current_hour))
        logging.warning("One-off test mode enabled; publication slot key=%s, content category=%02d", slot_text, slot_hour)
    else:
        slot_hour = int(slot_text) if slot_text.isdigit() else None
        if slot_hour not in SLOTS:
            raise RuntimeError("POST_SLOT باید یکی از ساعت‌های 08 تا 21 باشد یا برای تست یک‌باره با TEST- شروع شود.")
    state = get_state()
    data = drive_data()
    key_prefix = f"{jalali_string()}-{slot_text}-"
    if any(str(x).startswith(key_prefix) for x in state.get("published", [])):
        logging.info("این نوبت قبلاً منتشر شده؛ خروج.")
        return
    # Official calendar has priority over the ordinary hourly theme.
    post = choose_content(slot_hour, data)
    post_key = f"{jalali_string()}-{slot_text}-{post['id']}"
    if post_key in state.get("published", []):
        logging.info("این محتوا قبلاً منتشر شده؛ خروج.")
        return
    logo = get_logo(data)
    photo, credit = get_media(post, data, logo)
    text = caption(post, credit)
    result = send_photo(photo, text)
    if not DRY_RUN:
        record_success(state, post, slot_text, result)
    logging.info("Publication finished successfully: %s", post["title"])


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logging.exception("Publication stopped safely: %s", exc)
        sys.exit(1)
