
# -*- coding: utf-8 -*-
import os, io, re, json, base64, random, hashlib, logging, tempfile
import requests
import jdatetime
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError:
    arabic_reshaper = None
    get_display = None

# ================= CONFIG =================

TZ = ZoneInfo("Asia/Tehran")
TOKEN = os.getenv("BALETOKEN", "").strip()
CHANNEL = os.getenv("BALE_CHANNEL_ID", "@eskansazemehrespadana")
DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()
DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"
POST_SLOT = os.getenv("POST_SLOT", "").strip()

MAX_SIZE = 8 * 1024 * 1024
COMPANY = "اسکان سازه مهر اسپادانا"
SLOGAN = "مهندسی رویای شما با ما"
TAGS = (
    "#اسکان_سازه #اسکان_سازه_مهر_اسپادانا "
    "#مهندس_عمران #مهندسی_عمران #نظام_مهندسی "
    "#مهندسی_ساختمان #ساختمان_سازی #عمران #معماری #ساخت_وساز"
)

CALENDAR = "https://raw.githubusercontent.com/MiladJoodi/FarsiUI/main/calendar/years"

RSS_URLS = [
    x.strip() for x in os.getenv("NEWS_RSS_URLS", "").split(",")
    if x.strip()
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
log = logging.getLogger("eskan")
S = requests.Session()
S.headers["User-Agent"] = "EskanSazehPublisher/1.0"

# ================= CONTENT =================

INTRO = {
    "id": "company_intro_001",
    "title": "معرفی اسکان سازه مهر اسپادانا",
    "body": (
        "اسکان سازه مهر اسپادانا با ۱۸ سال تجربه در حوزه ساخت‌وساز، "
        "با تکیه بر دانش مهندسی و تجربه اجرایی در زمینه پروژه‌های "
        "عمرانی و ساختمانی فعالیت می‌کند.\n\n"
        "توجه به اصول فنی، کیفیت اجرا، مدیریت پروژه و هماهنگی "
        "بخش‌های مختلف ساختمان از محورهای فعالیت این مجموعه است.\n\n"
        "اسکان سازه مهر اسپادانا\n"
        "مهندسی رویای شما با ما"
    ),
    "category": "معرفی شرکت"
}

LESSONS = [
    ("مسیر انتقال بار در ساختمان",
     "بارهای ثقلی ساختمان معمولاً از دال به تیر، از تیر به ستون، "
     "از ستون به فونداسیون و در نهایت به خاک منتقل می‌شوند. "
     "شناخت این مسیر برای درک رفتار سازه ضروری است.",
     "structural load path"),
    ("عمل‌آوری بتن",
     "عمل‌آوری بتن با حفظ رطوبت و شرایط دمایی مناسب، به ادامه "
     "هیدراتاسیون سیمان کمک می‌کند. عمل‌آوری نامناسب می‌تواند "
     "مقاومت و دوام بتن را کاهش دهد.",
     "concrete curing"),
    ("هماهنگی نقشه‌های معماری و سازه",
     "پیش از اجرا باید نقشه‌های معماری، سازه و تأسیسات با یکدیگر "
     "تطبیق داده شوند. کنترل محل ستون‌ها، بازشوها، رایزرها و ترازها "
     "از دوباره‌کاری جلوگیری می‌کند.",
     "building architecture structural drawings"),
    ("متره و برآورد",
     "متره یعنی محاسبه مقدار عملیات و مصالح موردنیاز پروژه. "
     "برآورد نیز تعیین هزینه اجرای این عملیات با توجه به مقادیر، "
     "قیمت‌ها و شرایط پروژه است.",
     "construction quantity surveying"),
    ("تفاوت تیر و ستون",
     "تیر معمولاً بارهای وارد بر خود را به تکیه‌گاه‌ها منتقل می‌کند "
     "و تحت خمش و برش قرار می‌گیرد. ستون عضو قائم باربر است و "
     "نیروهای محوری و گاهی لنگر خمشی را تحمل می‌کند.",
     "reinforced concrete beam column"),
    ("شناخت خاک و طراحی فونداسیون",
     "طراحی فونداسیون باید با توجه به گزارش ژئوتکنیک انجام شود. "
     "ظرفیت باربری، نشست و شرایط آب زیرزمینی از عوامل مهم "
     "در انتخاب نوع و ابعاد پی هستند.",
     "building foundation soil"),
    ("کنترل کیفیت در کارگاه",
     "کنترل ابعاد، ترازها، مصالح و تطبیق عملیات با نقشه‌های مصوب "
     "باید در تمام مراحل پروژه انجام شود. ثبت نتایج کنترل‌ها "
     "به کاهش خطاهای اجرایی کمک می‌کند.",
     "construction site quality control"),
    ("ایمنی در ساختمان‌سازی",
     "آموزش نیروها، استفاده از تجهیزات حفاظت فردی، کنترل خطرات "
     "و برنامه‌ریزی ایمنی باید در تمام مراحل اجرای پروژه جدی گرفته شود.",
     "construction site safety")
]

FRIDAYS = [
    {
        "id": "friday_1",
        "title": "معمای مهندسی جمعه",
        "body": "اگر محیط یک مستطیل ۳۰ متر و طول آن دو برابر عرض باشد، "
                "طول و عرض آن چند متر است؟ پاسخ خود را محاسبه کنید!"
    },
    {
        "id": "friday_2",
        "title": "دانستنی جمعه",
        "body": "در طراحی سازه فقط مقاومت مهم نیست؛ سختی، شکل‌پذیری، "
                "دوام و عملکرد مناسب در زمان بهره‌برداری نیز اهمیت دارند. "
                "به نظر شما کدام‌یک بیشتر نادیده گرفته می‌شود؟"
    },
    {
        "id": "friday_3",
        "title": "چالش کوتاه عمران",
        "body": "چرا محل قرارگیری ستون‌ها باید از همان مراحل اولیه "
                "طراحی معماری مورد توجه قرار بگیرد؟ یک دلیل فنی بنویسید."
    }
]

# ================= DATE =================

def now():
    return datetime.now(TZ)

def jdate(dt=None):
    d = jdatetime.date.fromgregorian(date=(dt or now()).date())
    return f"{d.year:04d}/{d.month:02d}/{d.day:02d}"

def jiso(dt=None):
    d = jdatetime.date.fromgregorian(date=(dt or now()).date())
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"

def weekday():
    return jdatetime.date.fromgregorian(date=now().date()).weekday()

def slot():
    return f"{int(POST_SLOT):02d}" if POST_SLOT else now().strftime("%H")

def tomorrow():
    return now() + timedelta(days=1)

def stable_id(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:20]

def fa(text):
    text = str(text or "")
    if arabic_reshaper and get_display:
        try:
            return get_display(arabic_reshaper.reshape(text))
        except Exception:
            pass
    return text

# ================= CALENDAR =================

def calendar_events(dt):
    year = jdatetime.date.fromgregorian(date=dt.date()).year
    target = jiso(dt)
    events = []

    for kind in ("holidays", "events"):
        url = f"{CALENDAR}/{year}/{kind}.json"
        try:
            r = S.get(url, timeout=15)
            r.raise_for_status()
            for item in r.json().get("items", []):
                title = item.get("title", {})
                if isinstance(title, dict):
                    title = title.get("fa", "")
                if item.get("date") == target and title:
                    events.append({
                        "title": title,
                        "holiday": bool(item.get("isHoliday"))
                    })
        except Exception as e:
            log.warning("Calendar unavailable: %s", e)

    return events

def calendar_post(events, dt):
    titles = "\n".join("• " + x["title"] for x in events)
    return {
        "id": "calendar_" + stable_id(jiso(dt) + titles),
        "title": "مناسبت‌های امروز",
        "body": f"امروز {jdate(dt)}:\n\n{titles}\n\n"
                "این مناسبت را گرامی می‌داریم.",
        "category": "مناسبت"
    }

# ================= DRIVE CONNECTOR =================

def drive(payload):
    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError("تنظیمات اتصال Google Drive ناقص است.")
    payload["key"] = DRIVE_KEY
    r = S.post(DRIVE_URL, json=payload, timeout=40)
    r.raise_for_status()
    data = r.json()
    if data.get("ok") is False:
        raise RuntimeError(data.get("error", "Drive error"))
    return data

def get_state():
    result = drive({"action": "get_state"})
    state = result.get("state")
    if not isinstance(state, dict):
        raise RuntimeError("پاسخ سابقه انتشار معتبر نیست.")
    return state

def save_state(state):
    result = drive({"action": "save_state", "state": state})
    if not result.get("saved"):
        raise RuntimeError("ذخیره سابقه انتشار ناموفق بود.")

def drive_data():
    return drive({"action": "get_data"}).get("data", {})

def drive_file(file_id):
    result = drive({"action": "get_file", "fileId": file_id})
    raw = base64.b64decode(result["base64"])
    if len(raw) > MAX_SIZE:
        raise ValueError("فایل بزرگ‌تر از ۸ مگابایت است.")
    return raw, result.get("mimeType", "")

def logo_data(data):
    logo = data.get("logo") or {}
    if not logo.get("id"):
        return None
    try:
        raw, mime = drive_file(logo["id"])
        return raw if mime.startswith("image/") else None
    except Exception as e:
        log.warning("Logo unavailable: %s", e)
        return None

# ================= INTERNET IMAGE SEARCH =================

def search_commons_image(query):
    """
    جست‌وجوی تصویر در Wikimedia Commons.
    فقط تصاویر با مجوز قابل شناسایی انتخاب می‌شوند.
    """
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": 6,
        "gsrlimit": 12,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "iiurlwidth": 1200
    }

    try:
        r = S.get(
            "https://commons.wikimedia.org/w/api.php",
            params=params,
            timeout=25
        )
        r.raise_for_status()

        pages = r.json().get("query", {}).get("pages", {})
        candidates = []

        for page in pages.values():
            info = page.get("imageinfo", [{}])[0]
            meta = info.get("extmetadata", {})
            license_name = meta.get("LicenseShortName", {}).get("value", "")
            artist = meta.get("Artist", {}).get("value", "")
            page_url = info.get("descriptionurl", "")
            image_url = info.get("thumburl") or info.get("url", "")

            if not image_url or not page_url:
                continue

            if not any(x in license_name.lower() for x in (
                "cc", "public domain", "pd"
            )):
                continue

            candidates.append({
                "url": image_url,
                "page": page_url,
                "license": license_name,
                "artist": re.sub(r"<[^>]*>", "", artist)[:250]
            })

        return random.choice(candidates) if candidates else None

    except Exception as e:
        log.warning("Image search failed: %s", e)
        return None

def download_image(item):
    r = S.get(item["url"], timeout=35)
    r.raise_for_status()
    if len(r.content) > MAX_SIZE:
        raise ValueError("تصویر بزرگ‌تر از ۸ مگابایت است.")
    return r.content

# ================= VIDEO SEARCH =================

def search_commons_video(query):
    """
    جست‌وجوی فایل ویدئویی در Wikimedia Commons.
    ویدئو فقط در صورت داشتن مجوز قابل شناسایی و حجم مناسب
    برای ارسال مستقیم انتخاب می‌شود.
    """
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"filetype:video {query}",
        "gsrnamespace": 6,
        "gsrlimit": 10,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata"
    }

    try:
        r = S.get(
            "https://commons.wikimedia.org/w/api.php",
            params=params,
            timeout=25
        )
        r.raise_for_status()

        pages = r.json().get("query", {}).get("pages", {})

        for page in pages.values():
            info = page.get("imageinfo", [{}])[0]
            meta = info.get("extmetadata", {})
            license_name = meta.get("LicenseShortName", {}).get("value", "")
            url = info.get("url", "")
            page_url = info.get("descriptionurl", "")

            if not url or not page_url:
                continue

            if not url.lower().endswith((".mp4", ".webm", ".ogv", ".ogg")):
                continue

            if not any(x in license_name.lower() for x in (
                "cc", "public domain", "pd"
            )):
                continue

            return {
                "url": url,
                "page": page_url,
                "license": license_name
            }

    except Exception as e:
        log.warning("Video search failed: %s", e)

    return None

# ================= BRAND IMAGE =================

def brand_image(raw, logo=None):
    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    w, h = img.size
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try:
        font = ImageFont.truetype(font_path, max(18, w // 45))
    except Exception:
        font = ImageFont.load_default()

    if logo:
        try:
            mark = Image.open(io.BytesIO(logo)).convert("RGBA")
            mark.thumbnail((w // 5, h // 6))
            overlay.alpha_composite(mark, (15, 15))
        except Exception:
            pass

    text = fa(COMPANY)
    box = draw.textbbox((0, 0), text, font=font)
    th = box[3] - box[1]
    y = h - th - 35
    draw.rectangle((0, y, w, h), fill=(0, 0, 0, 170))
    draw.text((20, y + 10), text, font=font, fill="white")

    result = Image.alpha_composite(img, overlay).convert("RGB")
    out = io.BytesIO()
    result.save(out, "JPEG", quality=86, optimize=True)
    data = out.getvalue()

    if len(data) > MAX_SIZE:
        raise ValueError("تصویر نهایی بیش از ۸ مگابایت است.")
    return data

# ================= OFFICIAL RSS NEWS =================

def official_news():
    for url in RSS_URLS:
        try:
            r = S.get(url, timeout=20)
            r.raise_for_status()
            root = ET.fromstring(r.content)

            for item in root.findall(".//item"):
                title = item.findtext("title", "").strip()
                desc = item.findtext("description", "").strip()
                link = item.findtext("link", "").strip()
                pub = item.findtext("pubDate", "").strip()

                if not title or not link or not pub:
                    continue

                try:
                    dt = parsedate_to_datetime(pub)
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=TZ)
                    age = now() - dt.astimezone(TZ)
                    if age < timedelta(0) or age > timedelta(hours=48):
                        continue
                except Exception:
                    continue

                desc = re.sub(r"<[^>]+>", " ", desc)
                desc = re.sub(r"\s+", " ", desc).strip()

                return {
                    "id": "news_" + stable_id(link),
                    "title": title,
                    "body": desc[:800],
                    "category": "خبر",
                    "source": link
                }

        except Exception as e:
            log.warning("RSS error: %s", e)

    return None

# ================= CONTENT SELECTION =================

def select_post(state):
    used = set(state.get("content_ids", []))

    if INTRO["id"] not in used:
        return INTRO, None

    events = calendar_events(now())
    if events:
        important = [x for x in events if x["holiday"]]
        if important:
            return calendar_post(important, now()), None

    if weekday() == 6:
        available = [x for x in FRIDAYS if x["id"] not in used]
        item = random.choice(available or FRIDAYS)
        return {
            **item,
            "category": "سرگرمی"
        }, None

    news = official_news()
    if news:
        return news, None

    available = [x for x in LESSONS if x[0] not in used]
    lesson = random.choice(available or LESSONS)

    post = {
        "id": "lesson_" + stable_id(lesson[0]),
        "title": lesson[0],
        "body": lesson[1],
        "category": "آموزش عمران"
    }
    return post, lesson[2]

# ================= BALE =================

def bale(method, data=None, files=None):
    if not TOKEN:
        raise RuntimeError("GitHub Secret با نام BALETOKEN موجود نیست.")

    url = f"https://tapi.bale.ai/bot{TOKEN}/{method}"
    r = S.post(url, data=data, files=files, timeout=150)
    r.raise_for_status()
    result = r.json()

    if not result.get("ok"):
        raise RuntimeError(str(result))

    return result.get("result", {})

def send_text(caption):
    if DRY_RUN:
        log.info("DRY RUN TEXT:\n%s", caption)
        return {}
    return bale("sendMessage", {
        "chat_id": CHANNEL,
        "text": caption,
        "disable_web_page_preview": False
    })

def send_photo(raw, caption):
    if DRY_RUN:
        log.info("DRY RUN PHOTO:\n%s", caption)
        return {}
    return bale(
        "sendPhoto",
        {"chat_id": CHANNEL, "caption": caption},
        {"photo": ("eskan.jpg", raw, "image/jpeg")}
    )

def send_video(raw, caption):
    if DRY_RUN:
        log.info("DRY RUN VIDEO:\n%s", caption)
        return {}
    return bale(
        "sendVideo",
        {"chat_id": CHANNEL, "caption": caption},
        {"video": ("eskan.mp4", raw, "video/mp4")}
    )

# ================= CAPTION =================

def caption_for(post, media=None):
    text = (
        f"🏗 {COMPANY}\n"
        f"۱۸ سال تجربه در حوزه ساخت‌وساز\n\n"
        f"📌 {post['title']}\n\n"
        f"{post['body']}\n\n"
        f"{SLOGAN}\n\n{TAGS}"
    )

    if post.get("source"):
        text += f"\n\nمنبع خبر:\n{post['source']}"

    if media:
        text += (
            f"\n\nمنبع تصویر/ویدئو: {media['page']}"
            f"\nمجوز: {media['license']}"
        )
        if media.get("artist"):
            text += f"\nپدیدآورنده: {media['artist']}"

    return text

def tomorrow_reminder():
    dt = tomorrow()
    events = calendar_events(dt)
    if not events:
        return ""

    titles = "\n".join("• " + x["title"] for x in events)
    return f"\n\n📅 یادآوری فردا ({jdate(dt)}):\n{titles}"

# ================= PUBLISH =================

def main():
    current = now()
    date = jdate(current)
    current_slot = slot()

    log.info("Iranian date: %s", date)
    log.info("Tehran time: %s", current.isoformat())
    log.info("Slot: %s", current_slot)
    log.info("DRY_RUN: %s", DRY_RUN)

    if current_slot not in {"08", "11", "13", "16", "19", "21"}:
        raise RuntimeError("ساعت انتشار نامعتبر است.")

    state = get_state()
    key = f"{date}_{current_slot}"

    if key in state.get("published", []):
        log.info("Already published: %s", key)
        return

    post, search_query = select_post(state)
    drive_info = {}
    logo = None
    try:
        drive_info = drive_data()
        logo = logo_data(drive_info)
    except Exception as e:
        log.warning("Drive media unavailable: %s", e)

    caption = caption_for(post)
    if current_slot == "21":
        caption += tomorrow_reminder()

    sent = False

    # Educational post: search for a related image first.
    if search_query:
        image_item = search_commons_image(search_query)
        if image_item:
            try:
                raw = download_image(image_item)
                branded = brand_image(raw, logo)
                caption = caption_for(post, image_item)
                if current_slot == "21":
                    caption += tomorrow_reminder()
                result = send_photo(branded, caption)
                sent = True
            except Exception as e:
                log.warning("Internet image could not be published: %s", e)

        # If no image, search for a related educational video.
        if not sent:
            video_item = search_commons_video(search_query)
            if video_item:
                try:
                    response = S.get(video_item["url"], timeout=45)
                    response.raise_for_status()
                    if len(response.content) <= MAX_SIZE:
                        caption = caption_for(post, video_item)
                        if current_slot == "21":
                            caption += tomorrow_reminder()
                        result = send_video(response.content, caption)
                        sent = True
                except Exception as e:
                    log.warning("Video could not be published: %s", e)

    # Fallback: use a Drive photo/video.
    if not sent:
        try:
            media = random.choice(drive_info.get("mediaFiles", []))
            raw, mime = drive_file(media["id"])

            if mime.startswith("image/"):
                branded = brand_image(raw, logo)
                result = send_photo(branded, caption)
                sent = True

            elif mime.startswith("video/"):
                # Do not publish unbranded video as a company-branded video.
                log.info("Drive video skipped: no video watermark processor.")
        except Exception as e:
            log.warning("Drive media skipped: %s", e)

    if not sent:
        result = send_text(caption)

    if DRY_RUN:
        log.info("Dry run complete; state not changed.")
        return

    state.setdefault("published", []).append(key)
    state.setdefault("content_ids", []).append(post["id"])
    state.setdefault("records", []).append({
        "key": key,
        "post_id": post["id"],
        "message_id": str(result.get("message_id", "")),
        "jalali_date": date,
        "published_at": current.isoformat()
    })

    state["published"] = state["published"][-400:]
    state["content_ids"] = state["content_ids"][-200:]
    state["records"] = state["records"][-100:]

    save_state(state)
    log.info("SUCCESS: %s", post["title"])

if __name__ == "__main__":
    main()
