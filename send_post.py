# -*- coding: utf-8 -*-

import os
import io
import re
import json
import base64
import random
import logging
import requests
import jdatetime

from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps

# =========================================================
# تنظیمات اصلی شرکت
# =========================================================

COMPANY = "اسکان سازه مهر اسپادانا"
SLOGAN = "مهندسی رویای شما با ما"
EXPERIENCE = "با ۱۸ سال تجربه در صنعت ساختمان"

TIMEZONE = ZoneInfo("Asia/Tehran")
BALE_TOKEN = os.getenv("BALETOKEN", "").strip()
BALE_CHANNEL = os.getenv("BALE_CHANNEL_ID", "").strip()

DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()

DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"

MAX_FILE_SIZE = 8 * 1024 * 1024

LOGO_FILE_ID = "1Wx09LQdyVYO-EYKIFREkbnsbP8qskmaC"

PROJECT_FOLDER_IDS = [
    "1sUkfx7S8PhoB3a77voAfUxGMqpySq8JH",
    "1tIxZxFZPXLbTTFjK2RyZyrQ2prQXAfw-",
    "1BXUHusfDPuE6HgiWjvHb-670yGNAjy2K",
    "1dkd14B8EWPplWZerZgD1wb3gn6QOeiH8",
    "1XcVgX3T2q-VaQsE4ux_QWVbM5x3uN2HH",
]

HASHTAGS = (
    "#اسکان_سازه #اسکان_سازه_مهر_اسپادانا "
    "#مهندس_عمران #مهندسی_عمران #نظام_مهندسی "
    "#مهندسی_ساختمان #ساختمان_سازی #عمران "
    "#معماری #ساخت_وساز"
)

BALE_API = f"https://tapi.bale.ai/bot{BALE_TOKEN}"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# =========================================================
# محتوای معرفی شرکت
# شعار عمداً در این قسمت نوشته نشده تا دوبار تکرار نشود.
# =========================================================

INTRO = {
    "id": "company-introduction",
    "title": "معرفی شرکت اسکان سازه مهر اسپادانا",
    "body": (
        "شرکت اسکان سازه مهر اسپادانا با ۱۸ سال تجربه در صنعت ساختمان، "
        "در زمینه طراحی، مهندسی، اجرا و مدیریت پروژه‌های ساختمانی فعالیت می‌کند.\n\n"
        "ما با تکیه بر دانش فنی، تجربه اجرایی و نگاه مهندسی، "
        "برای تحقق ایده‌ها و ساخت فضاهایی ماندگار تلاش می‌کنیم.\n\n"
        "در این کانال، مطالب آموزشی عمران و ساختمان، "
        "تجربه‌های اجرایی، معرفی پروژه‌ها و تازه‌های صنعت ساختمان را دنبال کنید."
    )
}

# =========================================================
# محتوای آموزشی
# =========================================================

LESSONS = [
    {
        "id": "concrete-basics",
        "title": "بتن؛ از طرح اختلاط تا اجرا",
        "body": (
            "کیفیت بتن فقط به عیار سیمان وابسته نیست.\n\n"
            "نسبت آب به سیمان، دانه‌بندی سنگ‌دانه‌ها، "
            "تراکم مناسب و عمل‌آوری صحیح، نقش مهمی در مقاومت و دوام بتن دارند.\n\n"
            "در اجرای سازه‌های بتنی، کنترل کیفیت باید از زمان ساخت بتن "
            "تا پایان عمل‌آوری ادامه داشته باشد."
        ),
        "search": "concrete construction site reinforced concrete"
    },
    {
        "id": "rebar",
        "title": "نکات مهم در آرماتوربندی",
        "body": (
            "در آرماتوربندی، رعایت طول مهاری، طول وصله، "
            "فاصله میلگردها و پوشش بتن اهمیت زیادی دارد.\n\n"
            "کنترل نقشه‌های اجرایی پیش از بتن‌ریزی، "
            "از بسیاری از خطاهای اجرایی جلوگیری می‌کند."
        ),
        "search": "reinforced concrete rebar construction"
    },
    {
        "id": "load-path",
        "title": "مسیر انتقال بار در ساختمان",
        "body": (
            "بارهای وارد بر ساختمان باید از مسیر مشخصی منتقل شوند.\n\n"
            "در یک سازه متعارف، بار از دال به تیرها، "
            "از تیرها به ستون‌ها و سپس به فونداسیون و خاک منتقل می‌شود.\n\n"
            "شناخت مسیر انتقال بار، یکی از پایه‌های درک رفتار سازه است."
        ),
        "search": "building structural frame beams columns foundation"
    },
    {
        "id": "quantity-survey",
        "title": "متره و برآورد در پروژه‌های ساختمانی",
        "body": (
            "متره، محاسبه مقدار عملیات اجرایی بر اساس نقشه‌ها و مشخصات فنی است.\n\n"
            "برآورد نیز با استفاده از مقادیر متره‌شده و قیمت‌های مربوط، "
            "هزینه اجرای پروژه را مشخص می‌کند.\n\n"
            "دقت در نقشه‌خوانی و تفکیک ردیف‌های اجرایی، "
            "در کاهش خطای برآورد مؤثر است."
        ),
        "search": "construction quantity surveying building plans"
    },
    {
        "id": "construction-safety",
        "title": "ایمنی در کارگاه ساختمانی",
        "body": (
            "ایمنی کارگاه باید از مرحله تجهیز کارگاه جدی گرفته شود.\n\n"
            "استفاده از تجهیزات حفاظت فردی، ایمن‌سازی لبه‌های باز، "
            "کنترل داربست‌ها و آموزش نیروها از اقدامات ضروری هستند.\n\n"
            "هیچ برنامه زمان‌بندی نباید جایگزین الزامات ایمنی شود."
        ),
        "search": "construction site safety scaffolding"
    },
    {
        "id": "architectural-design",
        "title": "هماهنگی معماری و سازه",
        "body": (
            "هماهنگی نقشه‌های معماری و سازه باید پیش از شروع اجرا انجام شود.\n\n"
            "تداخل ستون‌ها با فضاهای معماری، محل بازشوها و مسیر تأسیسات "
            "از مواردی هستند که باید در مرحله طراحی بررسی شوند.\n\n"
            "هماهنگی به‌موقع، دوباره‌کاری و هزینه‌های اضافی را کاهش می‌دهد."
        ),
        "search": "architectural structural building design plans"
    },
    {
        "id": "foundation",
        "title": "فونداسیون؛ ارتباط ساختمان با زمین",
        "body": (
            "فونداسیون وظیفه انتقال بارهای سازه به خاک را بر عهده دارد.\n\n"
            "نوع فونداسیون به عواملی مانند بارهای ساختمان، "
            "شرایط ژئوتکنیکی و ظرفیت باربری خاک وابسته است.\n\n"
            "بررسی گزارش مکانیک خاک، بخش مهمی از تصمیم‌گیری مهندسی است."
        ),
        "search": "building foundation reinforced concrete construction"
    },
    {
        "id": "blueprint-reading",
        "title": "چرا نقشه‌خوانی در اجرا مهم است؟",
        "body": (
            "نقشه‌خوانی صحیح، پایه اجرای دقیق پروژه ساختمانی است.\n\n"
            "شناخت علائم، اندازه‌گذاری‌ها، محوربندی، "
            "مقیاس و ارتباط نقشه‌های معماری و سازه، "
            "به کاهش خطاهای اجرایی کمک می‌کند."
        ),
        "search": "architectural engineering construction blueprints"
    },
]

# =========================================================
# محتوای سرگرمی جمعه
# =========================================================

FRIDAY_POSTS = [
    {
        "id": "friday-riddle",
        "title": "معمای مهندسی جمعه",
        "body": (
            "یک معمای کوتاه برای علاقه‌مندان به عمران:\n\n"
            "اگر طول یک تیر دو برابر شود و سایر شرایط ثابت بمانند، "
            "آیا خیز تیر هم دو برابر می‌شود؟\n\n"
            "پاسخ خودتان را بنویسید؛ در پست بعدی درباره آن صحبت می‌کنیم."
        ),
        "search": "engineering construction building"
    },
    {
        "id": "friday-fact",
        "title": "دانستنی جمعه",
        "body": (
            "دانستنی ساختمانی:\n\n"
            "بتن در طول زمان و در شرایط مناسب، "
            "به دلیل ادامه فرایند هیدراتاسیون می‌تواند به کسب مقاومت ادامه دهد.\n\n"
            "به همین دلیل عمل‌آوری بتن اهمیت زیادی دارد."
        ),
        "search": "concrete curing construction"
    },
    {
        "id": "friday-challenge",
        "title": "چالش جمعه",
        "body": (
            "به نظر شما در یک پروژه ساختمانی، "
            "کدام مورد بیشترین نقش را در کاهش دوباره‌کاری دارد؟\n\n"
            "۱. نقشه‌خوانی دقیق\n"
            "۲. برنامه‌ریزی اجرایی\n"
            "۳. کنترل کیفیت\n"
            "۴. هماهنگی تیم‌های اجرایی\n\n"
            "نظر شما چیست؟"
        ),
        "search": "construction project team building"
    },
]

# =========================================================
# تاریخ شمسی
# =========================================================

def current_time():
    return datetime.now(TIMEZONE)


def jalali_date():
    now = current_time()
    return jdatetime.date.fromgregorian(date=now.date())


def date_string():
    d = jalali_date()
    return f"{d.year:04d}/{d.month:02d}/{d.day:02d}"


def slot():
    configured = os.getenv("POST_SLOT", "").strip()
    if configured:
        return configured

    hour = current_time().hour

    slots = ["08", "11", "13", "16", "19", "21"]
    selected = min(slots, key=lambda x: abs(int(x) - hour))
    return selected


def publication_key(post_id):
    return f"{date_string()}-{slot()}-{post_id}"


# =========================================================
# ارتباط با Google Drive Connector
# =========================================================

def drive_request(payload):
    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError("تنظیمات اتصال Google Drive کامل نیست.")

    payload["key"] = DRIVE_KEY

    response = requests.post(
        DRIVE_URL,
        json=payload,
        timeout=45
    )
    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(f"خطای Google Drive: {result}")

    return result


def get_drive_data():
    result = drive_request({"action": "get_data"})
    return result.get("data", {})


def get_drive_file(file_id):
    result = drive_request({
        "action": "get_file",
        "fileId": file_id
    })

    encoded = result.get("base64") or result.get("data")

    if not encoded:
        raise RuntimeError("محتوای فایل از Google Drive دریافت نشد.")

    return base64.b64decode(encoded)


def get_official_logo(drive_data):
    logo_info = drive_data.get("logo") or {}
    logo_id = logo_info.get("id") or LOGO_FILE_ID

    if not logo_id:
        raise RuntimeError("شناسه لوگوی رسمی شرکت موجود نیست.")

    logo_bytes = get_drive_file(logo_id)

    if not logo_bytes:
        raise RuntimeError("لوگوی رسمی شرکت دریافت نشد.")

    return logo_bytes


# =========================================================
# مدیریت سابقه انتشار
# =========================================================

def get_state():
    result = drive_request({"action": "get_state"})
    state = result.get("state")

    if not isinstance(state, dict):
        raise RuntimeError("سابقه انتشار از Google Drive قابل خواندن نیست.")

    state.setdefault("published", [])
    state.setdefault("records", [])
    state.setdefault("content_ids", [])

    return state


def save_state(state):
    drive_request({
        "action": "save_state",
        "state": state
    })


def already_published(state, key):
    return key in state.get("published", [])


def mark_published(state, key, post_id):
    state.setdefault("published", [])
    state.setdefault("records", [])
    state.setdefault("content_ids", [])

    state["published"].append(key)
    state["content_ids"].append(post_id)

    state["records"].append({
        "key": key,
        "post_id": post_id,
        "date": date_string(),
        "slot": slot(),
        "published_at": current_time().isoformat()
    })

    state["published"] = state["published"][-150:]
    state["content_ids"] = state["content_ids"][-150:]
    state["records"] = state["records"][-150:]

    save_state(state)


# =========================================================
# انتخاب عکس واقعی از پروژه‌های شرکت
# =========================================================

def select_project_photo(drive_data):
    media_files = drive_data.get("mediaFiles", [])

    project_media = []

    for item in media_files:
        folder_id = item.get("folderId")
        mime_type = item.get("mimeType", "")
        size = int(item.get("size", 0) or 0)

        if folder_id not in PROJECT_FOLDER_IDS:
            continue

        if not mime_type.startswith("image/"):
            continue

        if size <= 0 or size > MAX_FILE_SIZE:
            continue

        if not item.get("id"):
            continue

        project_media.append(item)

    if not project_media:
        raise RuntimeError(
            "عکس مناسبی از پوشه پروژه‌های شرکت پیدا نشد؛ "
            "برای معرفی شرکت از عکس اینترنتی استفاده نمی‌شود."
        )

    project_media.sort(
        key=lambda x: x.get("modifiedTime", ""),
        reverse=True
    )

    return project_media[0]


# =========================================================
# درج لوگوی رسمی روی تصویر
# =========================================================

def add_official_logo(photo_bytes, logo_bytes):
    photo = Image.open(io.BytesIO(photo_bytes)).convert("RGBA")
    logo = Image.open(io.BytesIO(logo_bytes)).convert("RGBA")

    max_logo_width = max(100, int(photo.width * 0.22))
    max_logo_height = max(70, int(photo.height * 0.18))

    logo.thumbnail(
        (max_logo_width, max_logo_height),
        Image.Resampling.LANCZOS
    )

    margin = max(20, int(photo.width * 0.025))
    padding = max(10, int(photo.width * 0.012))

    panel_width = logo.width + padding * 2
    panel_height = logo.height + padding * 2

    panel = Image.new(
        "RGBA",
        (panel_width, panel_height),
        (255, 255, 255, 220)
    )

    panel.alpha_composite(logo, (padding, padding))

    x = photo.width - panel_width - margin
    y = photo.height - panel_height - margin

    photo.alpha_composite(panel, (x, y))

    output = io.BytesIO()

    photo.convert("RGB").save(
        output,
        format="JPEG",
        quality=90,
        optimize=True
    )

    return output.getvalue()


# =========================================================
# جست‌وجوی عکس آموزشی از Wikimedia Commons
# =========================================================

def search_commons_image(query):
    api_url = "https://commons.wikimedia.org/w/api.php"

    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": 10,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
    }

    response = requests.get(
        api_url,
        params=params,
        headers={"User-Agent": "EskanSazehBaleBot/1.0"},
        timeout=30
    )
    response.raise_for_status()

    pages = response.json().get("query", {}).get("pages", {})

    candidates = []

    for page in pages.values():
        image_info = page.get("imageinfo", [])

        if not image_info:
            continue

        info = image_info[0]
        url = info.get("url", "")

        if not url.lower().endswith(
            (".jpg", ".jpeg", ".png", ".webp")
        ):
            continue

        metadata = info.get("extmetadata", {})

        license_name = metadata.get(
            "LicenseShortName", {}
        ).get("value", "")

        artist = metadata.get(
            "Artist", {}
        ).get("value", "")

        page_url = (
            "https://commons.wikimedia.org/wiki/"
            + requests.utils.quote(page.get("title", "").replace(" ", "_"))
        )

        candidates.append({
            "url": url,
            "license": license_name,
            "artist": re.sub("<[^>]+>", "", artist),
            "page_url": page_url
        })

    if not candidates:
        return None

    return random.choice(candidates)


def download_image(url):
    response = requests.get(url, timeout=40)
    response.raise_for_status()

    if len(response.content) > MAX_FILE_SIZE:
        return None

    return response.content


# =========================================================
# جست‌وجوی ویدئوی آموزشی
# لینک ویدئو به‌عنوان منبع تکمیلی در متن پست قرار می‌گیرد.
# =========================================================

def search_commons_video(query):
    api_url = "https://commons.wikimedia.org/w/api.php"

    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query + " filemime:video",
        "gsrnamespace": 6,
        "gsrlimit": 10,
        "prop": "imageinfo",
        "iiprop": "url",
    }

    try:
        response = requests.get(
            api_url,
            params=params,
            headers={"User-Agent": "EskanSazehBaleBot/1.0"},
            timeout=30
        )
        response.raise_for_status()

        pages = response.json().get("query", {}).get("pages", {})

        for page in pages.values():
            title = page.get("title", "")

            if not title:
                continue

            return (
                "https://commons.wikimedia.org/wiki/"
                + requests.utils.quote(title.replace(" ", "_"))
            )

    except Exception as exc:
        logging.warning("Video search failed: %s", exc)

    return None


# =========================================================
# ساخت کپشن
# شعار و هشتگ‌ها فقط یک‌بار درج می‌شوند.
# =========================================================

def make_caption(post, source_text=""):
    title = post.get("title", "").strip()

    body = post.get("body", "").strip()

    body = body.replace(SLOGAN, "").strip()

    parts = [
        f"🏗 {title}",
        body,
        SLOGAN,
        HASHTAGS
    ]

    if source_text:
        parts.insert(-2, source_text)

    caption = "\n\n".join(x for x in parts if x)

    return caption[:1000]


# =========================================================
# ارسال به بله
# =========================================================

def send_photo(photo_bytes, caption):
    if not BALE_TOKEN or not BALE_CHANNEL:
        raise RuntimeError(
            "BALETOKEN یا BALE_CHANNEL_ID تنظیم نشده است."
        )

    if DRY_RUN:
        logging.info("DRY_RUN: تصویر ارسال نمی‌شود.")
        logging.info("Caption: %s", caption)
        return True

    response = requests.post(
        f"{BALE_API}/sendPhoto",
        data={
            "chat_id": BALE_CHANNEL,
            "caption": caption
        },
        files={
            "photo": ("post.jpg", photo_bytes, "image/jpeg")
        },
        timeout=90
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(f"ارسال عکس ناموفق بود: {result}")

    return True


def send_text(text):
    if not BALE_TOKEN or not BALE_CHANNEL:
        raise RuntimeError(
            "BALETOKEN یا BALE_CHANNEL_ID تنظیم نشده است."
        )

    if DRY_RUN:
        logging.info("DRY_RUN: متن ارسال نمی‌شود.")
        logging.info("Text: %s", text)
        return True

    response = requests.post(
        f"{BALE_API}/sendMessage",
        data={
            "chat_id": BALE_CHANNEL,
            "text": text
        },
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError(f"ارسال متن ناموفق بود: {result}")

    return True


# =========================================================
# انتخاب محتوای روز
# =========================================================

def select_daily_post():
    today = jalali_date()

    # جمعه
    if today.weekday() == 4:
        return random.choice(FRIDAY_POSTS)

    # انتخاب چرخشی محتوای آموزشی
    index = (today.day + today.month) % len(LESSONS)

    return LESSONS[index]


# =========================================================
# انتشار معرفی شرکت
# فقط یک‌بار، با عکس پروژه واقعی و لوگوی رسمی
# =========================================================

def publish_company_introduction(state, drive_data, logo_bytes):
    key = "INTRO-COMPANY"

    if already_published(state, key):
        logging.info("Company introduction has already been published.")
        return False

    logging.info("Preparing company introduction post.")

    project_photo = select_project_photo(drive_data)

    logging.info(
        "Selected project photo: %s",
        project_photo.get("name", "")
    )

    original_photo = get_drive_file(project_photo["id"])

    branded_photo = add_official_logo(
        original_photo,
        logo_bytes
    )

    caption = make_caption(INTRO)

    if send_photo(branded_photo, caption):
        if not DRY_RUN:
            mark_published(
                state,
                key,
                INTRO["id"]
            )

        logging.info("Company introduction sent.")
        return True

    return False


# =========================================================
# انتشار پست‌های روزانه
# =========================================================

def publish_daily_post(state, drive_data, logo_bytes):
    post = select_daily_post()

    key = publication_key(post["id"])

    if already_published(state, key):
        logging.info("This publication slot has already been used.")
        return False

    logging.info(
        "Publishing: %s | Date: %s | Slot: %s",
        post["title"],
        date_string(),
        slot()
    )

    source_text = ""
    photo_bytes = None

    image_result = search_commons_image(post["search"])

    if image_result:
        try:
            downloaded = download_image(image_result["url"])

            if downloaded:
                photo_bytes = add_official_logo(
                    downloaded,
                    logo_bytes
                )

                attribution = (
                    f"منبع تصویر: Wikimedia Commons"
                )

                if image_result.get("artist"):
                    attribution += (
                        f" | پدیدآورنده: {image_result['artist']}"
                    )

                if image_result.get("license"):
                    attribution += (
                        f" | مجوز: {image_result['license']}"
                    )

                attribution += (
                    f"\nلینک منبع: {image_result['page_url']}"
                )

                source_text = attribution

        except Exception as exc:
            logging.warning("Image download failed: %s", exc)

    if not photo_bytes:
        video_url = search_commons_video(post["search"])

        if video_url:
            source_text = (
                "ویدئوی مرتبط برای مطالعه بیشتر:\n"
                + video_url
            )

    caption = make_caption(
        post,
        source_text=source_text
    )

    if photo_bytes:
        send_photo(photo_bytes, caption)
    else:
        send_text(caption)

    if not DRY_RUN:
        mark_published(
            state,
            key,
            post["id"]
        )

    logging.info("Daily post completed.")
    return True


# =========================================================
# اجرای اصلی
# =========================================================

def main():
    logging.info("Starting Bale publisher.")
    logging.info("Company: %s", COMPANY)
    logging.info("Date: %s", date_string())
    logging.info("Slot: %s", slot())
    logging.info("DRY_RUN: %s", DRY_RUN)

    if not BALE_TOKEN:
        raise RuntimeError("Secret با نام BALETOKEN پیدا نشد.")

    if not BALE_CHANNEL:
        raise RuntimeError("BALE_CHANNEL_ID خالی است.")

    # خواندن سابقه؛ در صورت خطا انتشار انجام نمی‌شود.
    state = get_state()

    # دریافت اطلاعات شرکت و لوگوی اصلی از Drive
    drive_data = get_drive_data()
    logo_bytes = get_official_logo(drive_data)

    # معرفی شرکت باید اولین پست باشد.
    if not already_published(state, "INTRO-COMPANY"):
        publish_company_introduction(
            state,
            drive_data,
            logo_bytes
        )
        return

    # پس از معرفی، انتشار محتوای روزانه
    publish_daily_post(
        state,
        drive_data,
        logo_bytes
    )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logging.exception("Publisher stopped.")
        raise
