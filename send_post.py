# -*- coding: utf-8 -*-

import os
import re
import json
import base64
import hashlib
import logging
import random
import textwrap
import xml.etree.ElementTree as ET

from io import BytesIO
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from PIL import Image, ImageDraw, ImageFont

try:
    import jdatetime
except ImportError:
    jdatetime = None


# =====================================================
# 1. CONFIGURATION
# =====================================================

TIMEZONE = ZoneInfo("Asia/Tehran")

BALE_TOKEN = os.getenv("BALETOKEN", "").strip()
CHANNEL_ID = os.getenv("BALE_CHANNEL_ID", "").strip()

DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"

POST_SLOT = os.getenv("POST_SLOT", "08").strip()

LOG_FILE = "publication_log.json"

VALID_SLOTS = ["08", "11", "13", "16", "19", "21"]

NEWS_RSS_URLS = [
    x.strip()
    for x in os.getenv("NEWS_RSS_URLS", "").split(",")
    if x.strip()
]

SLOGAN = "مهندسی رویای شما با ما"

HASHTAGS = """
#اسکان_سازه
#اسکان_سازه_مهر_اسپادانا
#مهندس_عمران
#مهندسی_عمران
#نظام_مهندسی
#مهندسی_ساختمان
#ساختمان_سازی
#عمران
#معماری
#ساخت_وساز
"""

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# =====================================================
# 2. DATE AND TIME
# =====================================================

def get_now():

    return datetime.now(TIMEZONE)


def get_date():

    now = get_now()

    if jdatetime:

        return jdatetime.datetime.fromgregorian(
            datetime=now.replace(tzinfo=None)
        ).strftime("%Y/%m/%d")

    return now.strftime("%Y-%m-%d")


def get_weekday():

    return get_now().weekday()


# =====================================================
# 3. PUBLICATION LOG
# =====================================================

def load_log():

    try:

        with open(LOG_FILE, "r", encoding="utf-8") as file:

            data = json.load(file)

            if isinstance(data, dict):
                return data

    except FileNotFoundError:
        pass

    except Exception as error:

        logging.warning(
            "Log loading error: %s",
            error
        )

    return {}


def save_log(data):

    temporary = LOG_FILE + ".tmp"

    with open(temporary, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2
        )

    os.replace(temporary, LOG_FILE)


def make_post_id(slot):

    raw = f"{get_date()}-{slot}"

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()


# =====================================================
# 4. GOOGLE DRIVE CONNECTOR
# =====================================================

def drive_request(action="get_data", file_id=None):

    if not DRIVE_URL or not DRIVE_KEY:

        raise RuntimeError(
            "Google Drive credentials are missing."
        )

    payload = {
        "key": DRIVE_KEY,
        "action": action
    }

    if file_id:

        payload["fileId"] = file_id

    response = requests.post(
        DRIVE_URL,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if not isinstance(result, dict):

        raise RuntimeError(
            "Invalid Google Drive response."
        )

    if not result.get("success"):

        raise RuntimeError(
            result.get("error", "Google Drive request failed.")
        )

    return result.get("data", {})


def get_company_data():

    data = drive_request("get_data")

    if not isinstance(data, dict) or not data:

        raise RuntimeError(
            "Company data could not be loaded."
        )

    return data


# =====================================================
# 5. COMPANY LOGO
# =====================================================

def get_logo(company_data):

    logo_info = company_data.get("logo")

    if not isinstance(logo_info, dict):

        raise RuntimeError(
            "Company logo information is missing."
        )

    file_id = (
        logo_info.get("fileId")
        or logo_info.get("id")
    )

    if not file_id:

        raise RuntimeError(
            "Company logo file ID is missing."
        )

    result = drive_request(
        "get_file",
        file_id
    )

    if isinstance(result, dict):

        encoded = (
            result.get("content")
            or result.get("base64")
            or result.get("data")
        )

    elif isinstance(result, str):

        encoded = result

    else:

        encoded = None

    if isinstance(encoded, dict):

        encoded = (
            encoded.get("content")
            or encoded.get("base64")
        )

    if not encoded:

        raise RuntimeError(
            "Logo data was not returned by Drive."
        )

    if encoded.startswith("data:") and "," in encoded:

        encoded = encoded.split(",", 1)[1]

    try:

        return base64.b64decode(encoded)

    except Exception as error:

        raise RuntimeError(
            f"Logo decoding failed: {error}"
        )


# =====================================================
# 6. EDUCATIONAL CONTENT
# =====================================================

EDUCATIONAL_POSTS = [

    {
        "title": "مسیر انتقال بار در ساختمان",

        "text": """
در ساختمان، بارها باید از اجزای بالایی به زمین منتقل شوند.

مسیر معمول انتقال بار ثقلی:

۱. دال سقف
۲. تیرها
۳. ستون‌ها
۴. فونداسیون
۵. خاک زیر پی

شناخت مسیر انتقال بار یکی از اصول مهم مهندسی سازه است.

نکته مهندسی:
تغییر یا حذف نامناسب اعضای باربر می‌تواند رفتار سازه را مختل کند.
"""
    },

    {
        "title": "بتن چیست؟",

        "text": """
بتن یکی از پرکاربردترین مصالح ساختمانی است.

اجزای اصلی بتن معمولی:

۱. سیمان
۲. آب
۳. سنگدانه ریز
۴. سنگدانه درشت

کیفیت مصالح، نسبت آب به سیمان، تراکم و عمل‌آوری بر مقاومت بتن اثر دارند.

نکته:
افزودن بی‌رویه آب به بتن می‌تواند مقاومت و دوام آن را کاهش دهد.
"""
    },

    {
        "title": "نقشه خوانی ساختمان",

        "text": """
پلان معماری نمایش افقی ساختمان در یک تراز مشخص است.

در نقشه پلان موارد زیر دیده می‌شوند:

۱. دیوارها
۲. درها و پنجره‌ها
۳. ابعاد فضاها
۴. راه پله
۵. ستون‌ها
۶. اندازه گذاری

برای شروع نقشه خوانی ابتدا مقیاس و علائم نقشه را بشناسید.
"""
    },

    {
        "title": "متره و برآورد",

        "text": """
متره یعنی اندازه گیری مقدار عملیات اجرایی ساختمان.

موارد مهم در متره:

۱. خاک برداری
۲. بتن ریزی
۳. آرماتوربندی
۴. قالب بندی
۵. دیوارچینی
۶. نازک کاری

برآورد هزینه با استفاده از مقادیر متره و قیمت های مربوط انجام می شود.
"""
    },

    {
        "title": "وظیفه فونداسیون",

        "text": """
فونداسیون وظیفه انتقال نیروهای سازه به زمین را دارد.

انتخاب نوع پی به عوامل زیر وابسته است:

۱. بارهای ساختمان
۲. مشخصات خاک
۳. سطح آب زیرزمینی
۴. شرایط همسایگی
۵. محدودیت های اجرایی

طراحی پی باید بر اساس محاسبات مهندسی و گزارش ژئوتکنیک انجام شود.
"""
    },

    {
        "title": "عمل آوری بتن",

        "text": """
عمل آوری بتن برای حفظ رطوبت و فراهم کردن شرایط مناسب هیدراتاسیون سیمان انجام می شود.

روش های متداول:

۱. آب رسانی کنترل شده
۲. پوشش مرطوب
۳. مواد عمل آوری مجاز

عمل آوری صحیح به افزایش دوام و دستیابی به مقاومت مورد انتظار بتن کمک می کند.
"""
    },

    {
        "title": "تفاوت تیر و ستون",

        "text": """
تیر و ستون از اعضای اصلی سازه هستند.

تیر:
معمولاً تحت خمش و برش قرار می گیرد.

ستون:
عمدتاً نیروی محوری و در بسیاری از موارد لنگر خمشی را تحمل می کند.

طراحی این اعضا باید بر اساس ضوابط معتبر مهندسی انجام شود.
"""
    }

]


# =====================================================
# 7. FRIDAY CONTENT
# =====================================================

FRIDAY_POSTS = [

    {
        "title": "معمای مهندسی جمعه",

        "text": """
یک ساختمان سه طبقه را تصور کنید.

اگر بار سقف به تیر منتقل شود، تیر معمولاً بار را به کدام اعضا منتقل می کند؟

الف) ستون ها
ب) پنجره ها
ج) کف پوش ها

پاسخ: ستون ها یا دیگر اعضای باربر، بسته به سیستم سازه ای.

جمعه مهندسی مبارک!
"""
    },

    {
        "title": "دانستنی مهندسی",

        "text": """
آیا می دانستید؟

در طراحی ساختمان فقط مقاومت اهمیت ندارد.

سختی، شکل پذیری، پایداری، دوام و کیفیت اجرا نیز اهمیت دارند.

یک سازه خوب باید رفتار مناسبی در شرایط مختلف داشته باشد.
"""
    },

    {
        "title": "چالش نقشه خوانی",

        "text": """
مقیاس ۱:۱۰۰ در نقشه یعنی چه؟

هر یک سانتی متر روی نقشه معادل یک متر در واقعیت است.

این مقیاس یکی از مقیاس های متداول نقشه های معماری است.

جمعه خوشی داشته باشید!
"""
    }

]


# =====================================================
# 8. RSS NEWS
# =====================================================

def get_news():

    for url in NEWS_RSS_URLS:

        try:

            response = requests.get(
                url,
                timeout=20,
                headers={
                    "User-Agent": "EskanSazehNewsBot/1.0"
                }
            )

            response.raise_for_status()

            root = ET.fromstring(
                response.content
            )

            items = root.findall(".//item")

            for item in items:

                title = (
                    item.findtext("title") or ""
                ).strip()

                link = (
                    item.findtext("link") or ""
                ).strip()

                description = (
                    item.findtext("description") or ""
                ).strip()

                pub_date = (
                    item.findtext("pubDate") or ""
                ).strip()

                if not title or not link:

                    continue

                description = re.sub(
                    r"<[^>]+>",
                    " ",
                    description
                )

                description = re.sub(
                    r"\s+",
                    " ",
                    description
                ).strip()

                if len(description) > 700:

                    description = description[:697] + "..."

                return {
                    "title": title,
                    "description": description,
                    "link": link,
                    "date": pub_date
                }

        except Exception as error:

            logging.warning(
                "RSS error %s: %s",
                url,
                error
            )

    return None


# =====================================================
# 9. COMPANY INTRODUCTION
# =====================================================

def company_intro(company_data):

    company_name = (
        company_data.get("company")
        or "اسکان سازه مهر اسپادانا"
    )

    text = f"""
{company_name}

به کانال رسمی اسکان سازه مهر اسپادانا خوش آمدید.

ما در این کانال مطالب تخصصی و کاربردی حوزه عمران و ساختمان را منتشر می کنیم.

موضوعات کانال:

• مهندسی عمران و سازه
• طراحی و اجرای ساختمان
• بتن و سازه های بتنی
• نقشه خوانی
• متره و برآورد
• معماری و طراحی داخلی
• معرفی پروژه های ساختمانی
• اخبار و مقررات صنعت ساختمان

مهندسی رویای شما با ما
"""

    return {
        "title": "معرفی اسکان سازه مهر اسپادانا",
        "text": text
    }


# =====================================================
# 10. POST SELECTION
# =====================================================

def choose_post(slot, company_data):

    log = load_log()

    if not log:

        return company_intro(company_data)

    if get_weekday() == 4:

        return random.choice(FRIDAY_POSTS)

    if slot == "13":

        news = get_news()

        if news:

            return {
                "title": "خبر حوزه ساختمان",

                "text": f"""
📰 {news['title']}

{news['description']}

منبع:
{news['link']}

تاریخ منبع:
{news['date']}
"""
            }

    indexes = {

        "08": 0,
        "11": 1,
        "13": 2,
        "16": 3,
        "19": 4,
        "21": 5

    }

    index = indexes.get(slot, 0)

    return EDUCATIONAL_POSTS[
        index % len(EDUCATIONAL_POSTS)
    ]


# =====================================================
# 11. FONT
# =====================================================

def get_font(size):

    paths = [

        "fonts/Vazirmatn-Regular.ttf",

        "Vazirmatn-Regular.ttf",

        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    ]

    for path in paths:

        if os.path.exists(path):

            try:

                return ImageFont.truetype(
                    path,
                    size
                )

            except Exception:
                pass

    return ImageFont.load_default()


# =====================================================
# 12. IMAGE CARD
# =====================================================

def create_card(title, body, logo_bytes):

    width = 1080
    height = 1080

    image = Image.new(
        "RGB",
        (width, height),
        "#f3f5f7"
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (0, 0, width, 185),
        fill="#17365d"
    )

    draw.rectangle(
        (0, 955, width, 1080),
        fill="#17365d"
    )

    title_font = get_font(48)
    body_font = get_font(31)
    footer_font = get_font(25)

    title_lines = textwrap.wrap(
        title,
        width=25
    )

    y = 50

    for line in title_lines[:2]:

        draw.text(
            (width - 65, y),
            line,
            fill="white",
            font=title_font,
            anchor="ra"
        )

        y += 60

    lines = []

    for paragraph in body.strip().splitlines():

        if not paragraph.strip():

            lines.append("")

        else:

            lines.extend(
                textwrap.wrap(
                    paragraph.strip(),
                    width=43
                )
            )

    y = 235

    for line in lines[:11]:

        if line:

            draw.text(
                (width - 65, y),
                line,
                fill="#17202a",
                font=body_font,
                anchor="ra"
            )

        y += 55

    draw.text(
        (width - 60, 995),
        SLOGAN,
        fill="white",
        font=footer_font,
        anchor="ra"
    )

    try:

        logo = Image.open(
            BytesIO(logo_bytes)
        ).convert("RGBA")

        logo.thumbnail(
            (170, 135)
        )

        image.paste(
            logo,
            (45, 22),
            logo
        )

    except Exception as error:

        raise RuntimeError(
            f"Logo overlay failed: {error}"
        )

    output = BytesIO()

    image.save(
        output,
        format="JPEG",
        quality=90
    )

    output.seek(0)

    return output


# =====================================================
# 13. BALE PUBLISHER
# =====================================================

def publish_photo(image_file, caption):

    if DRY_RUN:

        logging.info(
            "DRY RUN: No message sent."
        )

        logging.info(
            "Caption preview:\n%s",
            caption
        )

        return True

    if not BALE_TOKEN:

        raise RuntimeError(
            "BALETOKEN is missing."
        )

    if not CHANNEL_ID:

        raise RuntimeError(
            "BALE_CHANNEL_ID is missing."
        )

    url = (
        f"https://tapi.bale.ai/bot"
        f"{BALE_TOKEN}/sendPhoto"
    )

    response = requests.post(
        url,
        data={
            "chat_id": CHANNEL_ID,
            "caption": caption
        },
        files={
            "photo": (
                "eskan-post.jpg",
                image_file,
                "image/jpeg"
            )
        },
        timeout=90
    )

    response.raise_for_status()

    result = response.json()

    if not result.get(
        "ok",
        result.get("success", False)
    ):

        raise RuntimeError(
            f"Bale API error: {result}"
        )

    return True


# =====================================================
# 14. MAIN
# =====================================================

def main():

    if POST_SLOT not in VALID_SLOTS:

        raise RuntimeError(
            f"Invalid publication slot: {POST_SLOT}"
        )

    post_id = make_post_id(
        POST_SLOT
    )

    log = load_log()

    if post_id in log:

        logging.info(
            "This publication slot has already been processed."
        )

        return

    logging.info(
        "Starting publication slot: %s",
        POST_SLOT
    )

    logging.info(
        "Date: %s",
        get_date()
    )

    logging.info(
        "DRY_RUN: %s",
        DRY_RUN
    )

    company_data = get_company_data()

    logo = get_logo(
        company_data
    )

    post = choose_post(
        POST_SLOT,
        company_data
    )

    caption = (
        f"🏗️ {post['title']}\n\n"
        f"{post['text'].strip()}\n\n"
        f"{SLOGAN}\n\n"
        f"{HASHTAGS}"
    )

    card = create_card(
        post["title"],
        post["text"],
        logo
    )

    publish_photo(
        card,
        caption
    )

    log[post_id] = {

        "date": get_date(),

        "slot": POST_SLOT,

        "title": post["title"],

        "dry_run": DRY_RUN,

        "published": not DRY_RUN,

        "processed_at": get_now().isoformat()

    }

    save_log(log)

    logging.info(
        "Process completed successfully."
    )


# =====================================================
# 15. EXECUTION
# =====================================================

if __name__ == "__main__":

    main()
