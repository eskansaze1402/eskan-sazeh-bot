import os
import re
import json
import base64
import hashlib
import logging
import tempfile
import textwrap
import requests
import xml.etree.ElementTree as ET

from io import BytesIO
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

try:
    import jdatetime
except ImportError:
    jdatetime = None


# =====================================================
# CONFIGURATION
# =====================================================

TIMEZONE = ZoneInfo("Asia/Tehran")

BALE_TOKEN = os.getenv("BALETOKEN", "").strip()
DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"

CHANNEL_ID = os.getenv("BALE_CHANNEL_ID", "").strip()

NEWS_RSS_URLS = [
    x.strip()
    for x in os.getenv("NEWS_RSS_URLS", "").split(",")
    if x.strip()
]

LOG_FILE = "publication_log.json"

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

SLOGAN = "مهندسی رویای شما با ما"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


# =====================================================
# DATE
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
# PUBLICATION LOG
# =====================================================

def load_log():
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_log(data):
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def make_post_id(slot):
    raw = f"{get_date()}-{slot}"
    return hashlib.sha256(raw.encode()).hexdigest()


# =====================================================
# GOOGLE DRIVE CONNECTOR
# =====================================================

def drive_request(action="get_data", file_id=None):

    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError("Drive credentials are missing.")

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

    if not result.get("success"):
        raise RuntimeError(
            result.get("error", "Drive request failed")
        )

    return result.get("data", {})


def get_company_data():
    try:
        return drive_request("get_data")
    except Exception as e:
        logging.error("Drive error: %s", e)
        return {}


def get_logo(data):

    logo = data.get("logo")

    if not isinstance(logo, dict):
        return None

    file_id = logo.get("fileId")

    if not file_id:
        return None

    try:
        result = drive_request("get_file", file_id)

        encoded = (
            result.get("content")
            or result.get("base64")
            or result.get("data")
        )

        if not encoded:
            return None

        return base64.b64decode(encoded)

    except Exception as e:
        logging.error("Logo download failed: %s", e)
        return None


# =====================================================
# CONTENT
# =====================================================

EDUCATIONAL_POSTS = [

    {
        "title": "مسیر انتقال بار در ساختمان",
        "text": """
در یک ساختمان، بارها باید از اجزای بالایی به زمین منتقل شوند.

مسیر معمول انتقال بار ثقلی:

۱. دال سقف
۲. تیرها
۳. ستون‌ها
۴. فونداسیون
۵. خاک زیر پی

شناخت این مسیر یکی از اصول پایه در طراحی س

ازه است.

نکته مهندسی:
قطع یا تغییر نامناسب هر عضو باربر می‌تواند مسیر انتقال بار را مختل کند.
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

نسبت اختلاط، کیفیت مصالح، تراکم و عمل‌آوری بر مقاومت و دوام بتن اثر دارند.

نکته:
افزودن بی‌رویه آب به مخلوط بتن می‌تواند مقاومت و دوام آن را کاهش دهد.
"""
    },

    {
        "title": "شناخت نقشه پلان",
        "text": """
پلان معماری، نمای افقی ساختمان پس از برش فرضی در ارتفاع مشخص است.

در نقشه پلان معمولاً موارد زیر دیده می‌شود:

۱. دیوارها
۲. درها و پنجره‌ها
۳. ابعاد فضاها
۴. راه‌پله
۵. مبلمان و تجهیزات
۶. اندازه‌گذاری

برای نقشه‌خوانی دقیق، ابتدا باید مقیاس و علائم نقشه را بشناسیم.
"""
    },

    {
        "title": "متره و برآورد چیست؟",
        "text": """
متره به معنای اندازه‌گیری و محاسبه مقدار عملیات اجرایی ساختمان است.

در متره معمولاً مقدار موارد زیر محاسبه می‌شود:

۱. خاک‌برداری
۲. بتن‌ریزی
۳. آرماتوربندی
۴. قالب‌بندی
۵. دیوارچینی
۶. نازک‌کاری

برآورد هزینه با استفاده از مقادیر متره و قیمت‌های مربوط انجام می‌شود.
"""
    },

    {
        "title": "وظیفه فونداسیون",
        "text": """
فونداسیون وظیفه انتقال نیروهای سازه به زمین را بر عهده دارد.

انتخاب نوع پی به عوامل مختلفی وابسته است:

۱. بارهای وارد بر ساختمان
۲. مشخصات ژئوتکنیکی خاک
۳. سطح آب زیرزمینی
۴. شرایط همسایگی
۵. محدودیت‌های اجرایی

طراحی پی باید بر اساس محاسبات و ضوابط معتبر انجام شود.
"""
    },

    {
        "title": "اهمیت عمل‌آوری بتن",
        "text": """
عمل‌آوری بتن برای حفظ رطوبت و فراهم کردن شرایط مناسب هیدراتاسیون سیمان انجام می‌شود.

روش‌های متداول:

۱. آب‌پاشی کنترل‌شده
۲. پوشش مرطوب
۳. استفاده از پوشش‌های مناسب
۴. مواد عمل‌آوری مجاز

مدت و روش عمل‌آوری باید با توجه به شرایط پروژه و مشخصات فنی تعیین شود.
"""
    },

    {
        "title": "تفاوت تیر و ستون",
        "text": """
تیر و ستون دو عضو مهم سازه‌ای هستند.

تیر:
معمولاً بارهای عمود بر محور طولی خود را تحمل می‌کند و تحت خمش و برش قرار می‌گیرد.

ستون:
عمدتاً نیروی محوری و در بسیاری از موارد لنگر خمشی را تحمل می‌کند.

طراحی هر دو عضو باید بر اساس ترکیب بارها و ضوابط آیین‌نامه‌ای انجام شود.
"""
    }

]


FRIDAY_POSTS = [

    {
        "title": "معمای مهندسی جمعه",
        "text": """
یک ساختمان سه طبقه را تصور کنید.

اگر بار سقف به تیر منتقل شود، تیر بار را به کدام اعضا منتقل می‌کند؟

الف) ستون‌ها
ب) پنجره‌ها
ج) دیوارهای غیرسازه‌ای

پاسخ درست: معمولاً ستون‌ها یا اعضای باربر دیگر، بسته به سیستم سازه‌ای.

جمعه مهندسی مبارک!
"""
    },

    {
        "title": "دانستنی مهندسی",
        "text": """
آیا می‌دانستید؟

در طراحی ساختمان، فقط مقاومت مصالح مهم نیست.

سختی، شکل‌پذیری، پایداری، دوام و کیفیت اجرا نیز نقش اساسی دارند.

یک سازه خوب باید علاوه بر مقاومت، رفتار قابل‌قبولی در شرایط مختلف داشته باشد.
"""
    },

    {
        "title": "چالش نقشه‌خوانی",
        "text": """
در نقشه معماری، مقیاس ۱:۱۰۰ یعنی چه؟

یعنی هر یک سانتی‌متر روی نقشه معادل یک متر در واقعیت است.

این مقیاس یکی از مقیاس‌های متداول نقشه‌های معماری است.

جمعه‌تان خوش!
"""
    }

]


# =====================================================
# RSS NEWS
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

            root = ET.fromstring(response.content)

            items = root.findall(".//item")

            for item in items:

                title = item.findtext("title", "").strip()
                link = item.findtext("link", "").strip()
                description = item.findtext(
                    "description", ""
                ).strip()
                pub_date = item.findtext(
                    "pubDate", ""
                ).strip()

                if not title or not link:
                    continue

                description = re.sub(
                    r"<[^>]+>", " ", description
                )

description = re.sub(
                    r"\s+", " ", description
                ).strip()

                if len(description) > 700:
                    description = description[:700] + "..."

                return {
                    "title": title,
                    "description": description,
                    "link": link,
                    "date": pub_date
                }

        except Exception as e:
            logging.warning(
                "RSS source unavailable: %s | %s",
                url,
                e
            )

    return None


# =====================================================
# POST GENERATION
# =====================================================

def choose_post(slot):

    weekday = get_weekday()

    if weekday == 4:
        import random
        return random.choice(FRIDAY_POSTS)

    if slot == "13":
        news = get_news()

        if news:
            return {
                "title": "خبر روز حوزه ساختمان",
                "text": (
                    f"📰 {news['title']}\n\n"
                    f"{news['description']}\n\n"
                    f"منبع خبر:\n{news['link']}\n"
                    f"تاریخ منبع: {news['date']}"
                )
            }

    index = {
        "08": 0,
        "11": 1,
        "13": 2,
        "16": 3,
        "19": 4,
        "21": 5
    }.get(slot, 0)

    return EDUCATIONAL_POSTS[
        index % len(EDUCATIONAL_POSTS)
    ]


# =====================================================
# IMAGE GENERATION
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
                return ImageFont.truetype(path, size)
            except Exception:
                pass

    return ImageFont.load_default()


def create_card(title, body, logo_bytes=None):

    width = 1080
    height = 1080

    image = Image.new(
        "RGB",
        (width, height),
        "#f3f5f7"
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (0, 0, width, 180),
        fill="#17365d"
    )

    title_font = get_font(54)
    body_font = get_font(35)
    small_font = get_font(25)

    draw.text(
        (width - 65, 65),
        title,
        fill="white",
        font=title_font,
        anchor="ra"
    )

    lines = textwrap.wrap(body.strip(), width=36)

    y = 250

    for line in lines[:15]:

        draw.text(
            (width - 65, y),
            line,
            fill="#17202a",
            font=body_font,
            anchor="ra"
        )

        y += 55

    draw.rectangle(
        (0, 965, width, 1080),
        fill="#17365d"
    )

    draw.text(
        (width - 60, 1000),
        SLOGAN,
        fill="white",
        font=small_font,
        anchor="ra"
    )

    if logo_bytes:

        try:
            logo = Image.open(
                BytesIO(logo_bytes)
            ).convert("RGBA")

            logo.thumbnail((180, 130))

            image.paste(
                logo,
                (55, 20),
                logo
            )

        except Exception as e:
            logging.warning("Logo overlay failed: %s", e)

    output = BytesIO()

    image.save(
        output,
        format="JPEG",
        quality=90
    )

    output.seek(0)

    return output


# =====================================================
# BALE API
# =====================================================

def publish_photo(image_file, caption):

    if DRY_RUN:
        logging.info("DRY RUN: Photo not sent.")
        logging.info(caption)
        return True

    if not BALE_TOKEN:
        raise RuntimeError("BALETOKEN is missing.")

    if not CHANNEL_ID:
        raise RuntimeError("BALE_CHANNEL_ID is missing.")

    url = (
        f"https://tapi.bale.ai/bot"
        f"{BALE_TOKEN}/sendPhoto"
    )

    response = requests.post(
        url,
        data={
            "chat_id": CHANN

EL_ID,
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

    if not result.get("ok", result.get("success", False)):
        raise RuntimeError(str(result))

    return True


# =====================================================
# MAIN
# =====================================================

def main():

    slot = os.getenv("POST_SLOT", "08").strip()

    if slot not in ["08", "11", "13", "16", "19", "21"]:
        raise RuntimeError("Invalid publication slot.")

    post_id = make_post_id(slot)

    log = load_log()

    if post_id in log:
        logging.info("This post was already processed.")
        return

    company_data = get_company_data()

    if not company_data:
        raise RuntimeError(
            "Company data could not be loaded from Drive."
        )

    logo = get_logo(company_data)

    if not logo:
        raise RuntimeError(
            "Official company logo unavailable. Publication cancelled."
        )

    post = choose_post(slot)

    hashtags = HASHTAGS.strip()

    caption = (
        f"🏗️ {post['title']}\n\n"
        f"{post['text'].strip()}\n\n"
        f"{SLOGAN}\n\n"
        f"{hashtags}"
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
        "slot": slot,
        "title": post["title"],
        "published": not DRY_RUN
    }

    save_log(log)

    logging.info(
        "Process completed: %s",
        post["title"]
    )


if name == "__main__":
    main()

