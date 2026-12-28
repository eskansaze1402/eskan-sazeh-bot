
# -*- coding: utf-8 -*-
"""
Es kan Sazeh Mehr Espadana - Bale Auto Publisher
Timezone: Asia/Tehran
Required GitHub Secrets:
  BALETOKEN
  BALE_CHANNEL_ID
  DRIVE_WEB_APP_URL
  DRIVE_CONNECTOR_KEY

Optional Variables:
  DRY_RUN=true
  POST_SLOT=08
  NEWS_RSS_URLS=
"""

import os
import re
import io
import json
import time
import base64
import random
import logging
import hashlib
import subprocess
import tempfile
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse

import requests
import jdatetime
from PIL import Image, ImageDraw, ImageFont

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except Exception:
    arabic_reshaper = None
    get_display = None


# -------------------- CONFIG --------------------

TOKEN = os.getenv("BALETOKEN", "").strip()
CHANNEL = os.getenv("BALE_CHANNEL_ID", "@eskansazemehrespadana").strip()
DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"
POST_SLOT = os.getenv("POST_SLOT", "").strip()

TIMEZONE = ZoneInfo("Asia/Tehran")
COMPANY = "اسکان سازه مهر اسپادانا"
SLOGAN = "مهندسی رویای شما با ما"

MAX_MEDIA_BYTES = 8 * 1024 * 1024
REQUEST_TIMEOUT = 35

STATE_ACTION_GET = "get_state"
STATE_ACTION_SAVE = "save_state"

LOGO_TEXT = "اسکان سازه مهر اسپادانا"

HASHTAGS = (
    "#اسکان_سازه #اسکان_سازه_مهر_اسپادانا "
    "#مهندس_عمران #مهندسی_عمران #نظام_مهندسی "
    "#مهندسی_ساختمان #ساختمان_سازی #عمران "
    "#معماری #ساخت_وساز"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
log = logging.getLogger("bale-publisher")

session = requests.Session()
session.headers.update({"User-Agent": "Es kanSazehPublisher/1.0"})


# -------------------- CONTENT LIBRARY --------------------

EDUCATIONAL_POSTS = [
    {
        "id": "civil_001",
        "category": "عمران",
        "title": "مسیر انتقال بار در ساختمان",
        "body": (
            "در یک سازه متعارف، بارهای وارد بر ساختمان باید از مسیر مشخصی "
            "به زمین منتقل شوند.\n\n"
            "مسیر معمول انتقال بار ثقلی:\n"
            "دال → تیرها → ستون‌ها → فونداسیون → خاک\n\n"
            "شناخت این مسیر، یکی از پایه‌های مهم درک رفتار سازه است."
        )
    },
    {
        "id": "civil_002",
        "category": "بتن",
        "title": "نقش عمل‌آوری بتن",
        "body": (
            "عمل‌آوری بتن فقط آب‌پاشی ساده نیست.\n\n"
            "هدف اصلی، حفظ رطوبت و شرایط دمایی مناسب برای ادامه واکنش "
            "هیدراتاسیون سیمان است.\n\n"
            "عمل‌آوری نامناسب می‌تواند بر مقاومت و دوام بتن اثر منفی بگذارد."
        )
    },
    {
        "id": "civil_003",
        "category": "نقشه‌خوانی",
        "title": "قبل از اجرای سازه چه نقشه‌هایی را بررسی کنیم؟",
        "body": (
            "برای شروع اجرای یک پروژه ساختمانی، هماهنگی نقشه‌های معماری، "
            "سازه و تأسیسات اهمیت زیادی دارد.\n\n"
            "تطبیق بازشوها، محل رایزرها، ابعاد ستون‌ها و ترازها می‌تواند "
            "از بسیاری از دوباره‌کاری‌های کارگاهی جلوگیری کند."
        )
    },
    {
        "id": "civil_004",
        "category": "متره و برآورد",
        "title": "متره و برآورد چه کاربردی دارد؟",
        "body": (
            "متره، محاسبه مقدار عملیات و مصالح موردنیاز پروژه است.\n\n"
            "برآورد، تعیین هزینه‌های اجرای آن عملیات بر اساس مقادیر، "
            "قیمت‌ها و شرایط پروژه است.\n\n"
            "دقت در متره و برآورد، به تصمیم‌گیری اقتصادی بهتر کمک می‌کند."
        )
    },
    {
        "id": "civil_005",
        "category": "سازه",
        "title": "تفاوت تیر و ستون",
        "body": (
            "تیر و ستون هر دو از اعضای اصلی سازه هستند، اما نقش یکسانی ندارند.\n\n"
            "تیر معمولاً بارهای وارد بر خود را به تکیه‌گاه‌ها منتقل می‌کند "
            "و عمدتاً تحت خمش و برش قرار می‌گیرد.\n\n"
            "ستون عضو قائم باربر است که نیروهای محوری و در بسیاری از موارد "
            "لنگر خمشی را تحمل می‌کند."
        )
    },
    {
        "id": "civil_006",
        "category": "معماری",
        "title": "هماهنگی معماری و سازه",
        "body": (
            "یک طراحی موفق زمانی شکل می‌گیرد که معماری و سازه از ابتدا "
            "با یکدیگر هماهنگ باشند.\n\n"
            "جانمایی ستون‌ها، دهانه‌ها، پله، آسانسور و بازشوها باید "
            "با توجه به نیازهای معماری و الزامات سازه‌ای بررسی شود."
        )
    },
    {
        "id": "civil_007",
        "category": "کارگاه",
        "title": "اهمیت کنترل ابعاد در کارگاه",
        "body": (
            "کنترل ابعاد و ترازها پیش از اجرای هر مرحله، از اقدامات مهم "
            "کنترل کیفیت در پروژه‌های ساختمانی است.\n\n"
            "اندازه‌گیری دقیق، ثبت نتایج و تطبیق با نقشه‌های مصوب "
            "از بروز خطاهای اجرایی جلوگیری می‌کند."
        )
    },
    {
        "id": "civil_008",
        "category": "ایمنی",
        "title": "ایمنی؛ بخشی از کیفیت ساخت",
        "body": (
            "ایمنی کارگاه موضوعی جدا از کیفیت اجرای ساختمان نیست.\n\n"
            "برنامه‌ریزی ایمنی، آموزش نیروها، استفاده از تجهیزات حفاظت فردی "
            "و کنترل خطرات محیط کار باید در تمام مراحل پروژه جدی گرفته شود."
        )
    },
]

FRIDAY_POSTS = [
    {
        "id": "friday_001",
        "title": "معمای مهندسی جمعه",
        "body": (
            "یک معمای کوچک برای ذهن مهندسی شما!\n\n"
            "اگر طول یک مستطیل دو برابر عرض آن باشد و محیط آن ۳۰ متر باشد، "
            "طول و عرض آن چند متر است؟\n\n"
            "پاسخ خود را در ذهن محاسبه کنید و برای دوستانتان بفرستید."
        )
    },
    {
        "id": "friday_002",
        "title": "دانستنی جمعه",
        "body": (
            "دانستنی امروز:\n\n"
            "در طراحی سازه، فقط مقاومت مهم نیست؛ سختی، شکل‌پذیری، "
            "دوام و عملکرد مناسب در شرایط بهره‌برداری نیز اهمیت دارند.\n\n"
            "به نظر شما کدام‌یک در پروژه‌های ساختمانی بیشتر نادیده گرفته می‌شود؟"
        )
    },
    {
        "id": "friday_003",
        "title": "چالش کوتاه عمران",
        "body": (
            "چالش جمعه:\n\n"
            "به نظرتان چرا در یک ساختمان، محل قرارگیری ستون‌ها باید "
            "از همان مراحل اولیه طراحی معماری مورد توجه قرار بگیرد؟\n\n"
            "یک دلیل فنی برای این موضوع پیدا کنید."
        )
    },
]


# -------------------- DATE AND TEXT --------------------

def now_tehran():
    return datetime.now(TIMEZONE)


def jalali_date(dt=None):
    dt = dt or now_tehran()
    j = jdatetime.date.fromgregorian(date=dt.date())
    return f"{j.year:04d}/{j.month:02d}/{j.day:02d}"


def jalali_weekday(dt=None):
    dt = dt or now_tehran()
    return jdatetime.date.fromgregorian(date=dt.date()).weekday()


def normalize_slot(value):
    value = str(value or "").strip()
    if not value:
        return now_tehran().strftime("%H")
    if value.isdigit():
        return f"{int(value):02d}"
    return value


def shape_persian(text):
    if not text:
        return ""
    if arabic_reshaper and get_display:
        try:
            return get_display(arabic_reshaper.reshape(str(text)))
        except Exception:
            pass
    return str(text)


def make_post_text(title, body, source=None):
    parts = [
        f"🏗 {COMPANY}",
        "",
        f"📌 {title}",
        "",
        body.strip(),
        "",
        SLOGAN,
    ]

    if source:
        parts.extend(["", f"منبع: {source}"])

    parts.extend(["", HASHTAGS])
    return "\n".join(parts)


# -------------------- PERSISTENT STATE --------------------

def drive_request(payload):
    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError("DRIVE_WEB_APP_URL یا DRIVE_CONNECTOR_KEY تنظیم نشده است.")

    data = dict(payload)
    data["key"] = DRIVE_KEY

    response = session.post(
        DRIVE_URL,
        json=data,
        timeout=REQUEST_TIMEOUT
    )
    response.raise_for_status()

    result = response.json()
    if not isinstance(result, dict):
        raise RuntimeError("پاسخ نامعتبر از سرویس Google Apps Script")

    if result.get("ok") is False:
        raise RuntimeError(str(result.get("error", "خطای نامشخص Drive")))

    return result


def get_state():
    try:
        result = drive_request({"action": STATE_ACTION_GET})
        state = result.get("state", {})
        return state if isinstance(state, dict) else {}
    except Exception as exc:
        log.warning("Could not read persistent state: %s", exc)
        return {}


def save_state(state):
    result = drive_request({
        "action": STATE_ACTION_SAVE,
        "state": state
    })
    return result.get("ok", True)


def publication_key(date_text, slot):
    return f"{date_text}_{slot}"


def was_published(state, key):
    published = state.get("published", [])
    if not isinstance(published, list):
        return False
    return key in published


def mark_published(state, key, post_id):
    published = state.get("published", [])
    if not isinstance(published, list):
        published = []

    if key not in published:
        published.append(key)

    # Keep only the latest 400 publication keys.
    state["published"] = published[-400:]

    records = state.get("records", [])
    if not isinstance(records, list):
        records = []

    records.append({
        "key": key,
        "post_id": str(post_id or ""),
        "published_at": now_tehran().isoformat()
    })
    state["records"] = records[-100:]

    save_state(state)


# -------------------- GOOGLE DRIVE MEDIA --------------------

def fetch_drive_data():
    result = drive_request({"action": "get_data"})
    return result.get("data", result)


def fetch_drive_file(file_id):
    result = drive_request({
        "action": "get_file",
        "fileId": file_id
    })

    encoded = result.get("base64") or result.get("data")
    if not encoded:
        raise RuntimeError(f"فایل Drive فاقد محتوای Base64 است: {file_id}")

    if isinstance(encoded, str) and "," in encoded and encoded.startswith("data:"):
        encoded = encoded.split(",", 1)[1]

    raw = base64.b64decode(encoded)

    if len(raw) > MAX_MEDIA_BYTES:
        raise ValueError("حجم فایل بیشتر از ۸ مگابایت است.")

    return raw


def extract_media_items(drive_data):
    items = drive_data.get("mediaFiles", [])
    if isinstance(items, list):
        return items

    return []


def choose_media(drive_data, category=None):
    items = extract_media_items(drive_data)
    usable = []

    for item in items:
        if not isinstance(item, dict):
            continue

        file_id = (
            item.get("id")
            or item.get("fileId")
            or item.get("file_id")
        )

        mime = str(item.get("mimeType") or item.get("mime_type") or "").lower()

        if not file_id:
            continue

        if not (mime.startswith("image/") or mime.startswith("video/")):
            continue

        size = item.get("size")
        try:
            if size is not None and int(size) > MAX_MEDIA_BYTES:
                continue
        except (ValueError, TypeError):
            pass

        usable.append(item)

    if not usable:
        return None

    if category:
        matching = [
            item for item in usable
            if category in str(item.get("name", "")) or
               category in str(item.get("description", ""))
        ]
        if matching:
            usable = matching

    return random.choice(usable)


# -------------------- IMAGE AND VIDEO BRANDING --------------------

def find_font():
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    for path in candidates:
        if os.path.exists(path):
            return path

    return None


def add_logo_to_image(image_bytes, logo_bytes=None):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    width, height = image.size

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_path = find_font()
    font_size = max(18, int(width * 0.027))

    try:
        font = ImageFont.truetype(font_path, font_size) if font_path else ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()

    text = shape_persian(LOGO_TEXT)
    margin = max(12, int(width * 0.02))

    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    box_h = text_h + margin
    y = height - box_h - margin

    draw.rectangle(
        (0, y, width, height),
        fill=(0, 0, 0, 150)
    )

    draw.text(
        (width - text_w - margin, y + margin // 2),
        text,
        font=font,
        fill=(255, 255, 255, 255)
    )

    if logo_bytes:
        try:
            logo = Image.open(io.BytesIO(logo_bytes)).convert("RGBA")
            logo.thumbnail((int(width * 0.16), int(height * 0.12)))
            overlay.alpha_composite(
                logo,
                (margin, max(margin, y - logo.height - margin))
            )
        except Exception as exc:
            log.warning("Could not overlay logo image: %s", exc)

    result = Image.alpha_composite(image, overlay).convert("RGB")
    output = io.BytesIO()
    result.save(output, format="JPEG", quality=88, optimize=True)
    return output.getvalue()


def add_logo_to_video(video_bytes, logo_bytes=None):
    if not shutil_which("ffmpeg"):
        raise RuntimeError("FFmpeg در محیط اجرا نصب نیست.")

    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = os.path.join(temp_dir, "input.mp4")
        output_path = os.path.join(temp_dir, "output.mp4")

        with open(input_path, "wb") as file:
            file.write(video_bytes)

        # A readable text watermark is always added.
        watermark = "Eskan Sazeh Mehr Espadana"

        command = [
            "ffmpeg", "-y",
            "-i", input_path,
            "-vf",
            (
                "drawtext=text='Eskan Sazeh Mehr Espadana':"
                "fontcolor=white:fontsize=22:"
                "box=1:boxcolor=black@0.55:boxborderw=10:"
                "x=w-tw-20:y=h-th-20"
            ),
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "24",
            "-c:a", "aac",
            "-movflags", "+faststart",
            output_path
        ]

        subprocess.run(
            command,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=180
        )

        with open(output_path, "rb") as file:
            return file.read()


def shutil_which(command):
    from shutil import which
    return which(command)


# -------------------- BALE API --------------------

def bale_api(method):
    if not TOKEN:
        raise RuntimeError("GitHub Secret با نام دقیق BALETOKEN تنظیم نشده است.")

    return f"https://tapi.bale.ai/bot{TOKEN}/{method}"


def send_text(text):
    if DRY_RUN:
        log.info("DRY_RUN: متن ارسال نمی‌شود.")
        log.info("متن آماده:\n%s", text)
        return {"dry_run": True}

    response = session.post(
        bale_api("sendMessage"),
        json={
            "chat_id": CHANNEL,
            "text": text,
            "disable_web_page_preview": True
        },
        timeout=REQUEST_TIMEOUT
    )
    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(f"Bale sendMessage failed: {result}")

    return result.get("result", {})


def send_photo(photo_bytes, caption):
    if DRY_RUN:
        log.info("DRY_RUN: عکس ارسال نمی‌شود.")
        log.info("Caption:\n%s", caption)
        return {"dry_run": True}

    response = session.post(
        bale_api("sendPhoto"),
        data={
            "chat_id": CHANNEL,
            "caption": caption
        },
        files={
            "photo": ("branded.jpg", photo_bytes, "image/jpeg")
        },
        timeout=REQUEST_TIMEOUT
    )
    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(f"Bale sendPhoto failed: {result}")

    return result.get("result", {})


def send_video(video_bytes, caption):
    if DRY_RUN:
        log.info("DRY_RUN: ویدئو ارسال نمی‌شود.")
        log.info("Caption:\n%s", caption)
        return {"dry_run": True}

    response = session.post(
        bale_api("sendVideo"),
        data={
            "chat_id": CHANNEL,
            "caption": caption
        },
        files={
            "video": ("branded.mp4", video_bytes, "video/mp4")
        },
        timeout=180
    )
    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(f"Bale sendVideo failed: {result}")

    return result.get("result", {})


# -------------------- CONTENT SELECTION --------------------

def select_content(date_text, slot, state):
    used_ids = set(state.get("content_ids", []))

    is_friday = jalali_weekday() == 6

    if is_friday:
        pool = FRIDAY_POSTS
    else:
        pool = EDUCATIONAL_POSTS

    available = [
        item for item in pool
        if item["id"] not in used_ids
    ]

    if not available:
        available = pool

    chosen = random.choice(available)

    return chosen


def record_content_id(state, content_id):
    ids = state.get("content_ids", [])
    if not isinstance(ids, list):
        ids = []

    if content_id not in ids:
        ids.append(content_id)

    state["content_ids"] = ids[-200:]


# -------------------- MAIN PUBLICATION --------------------

def main():
    current = now_tehran()
    date_text = jalali_date(current)
    slot = normalize_slot(POST_SLOT or current.strftime("%H"))

    log.info("Starting publication slot: %s", slot)
    log.info("Date: %s", date_text)
    log.info("DRY_RUN: %s", DRY_RUN)

    key = publication_key(date_text, slot)
    state = get_state()

    if was_published(state, key):
        log.info("This slot has already been published. Skipping.")
        return

    content = select_content(date_text, slot, state)
    caption = make_post_text(
        content["title"],
        content["body"]
    )

    media = None
    drive_data = None

    if DRIVE_URL and DRIVE_KEY:
        try:
            drive_data = fetch_drive_data()
            media = choose_media(
                drive_data,
                category=content.get("category")
            )
        except Exception as exc:
            log.warning("Drive media unavailable: %s", exc)

    result = None

    if media:
        file_id = (
            media.get("id")
            or media.get("fileId")
            or media.get("file_id")
        )
        mime = str(
            media.get("mimeType")
            or media.get("mime_type")
            or ""
        ).lower()

        try:
            raw = fetch_drive_file(file_id)

            if mime.startswith("image/"):
                branded = add_logo_to_image(raw)
                result = send_photo(branded, caption)

            elif mime.startswith("video/"):
                branded = add_logo_to_video(raw)
                if len(branded) > MAX_MEDIA_BYTES:
                    log.warning("Branded video exceeds 8 MB; sending text instead.")
                    result = send_text(caption)
                else:
                    result = send_video(branded, caption)

        except Exception as exc:
            log.exception("Media processing/sending failed: %s", exc)
            result = send_text(caption)

    else:
        result = send_text(caption)

    if not DRY_RUN:
        post_id = ""
        if isinstance(result, dict):
            post_id = (
                result.get("message_id")
                or result.get("messageId")
                or ""
            )

        record_content_id(state, content["id"])
        mark_published(state, key, post_id)
        log.info("Publication completed and state saved.")
    else:
        log.info("DRY RUN completed. No publication state was saved.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log.exception("Publication failed.")
        raise
