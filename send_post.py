# -*- coding: utf-8 -*-
import os, re, json, base64, hashlib, logging, random, textwrap
import xml.etree.ElementTree as ET
from io import BytesIO
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

import requests
from PIL import Image, ImageDraw, ImageFont

import jdatetime
import arabic_reshaper
from bidi.algorithm import get_display

TZ = ZoneInfo("Asia/Tehran")
BASE = "https://tapi.bale.ai/bot"
TOKEN = os.getenv("BALETOKEN", "").strip()
CHANNEL = os.getenv("BALE_CHANNEL_ID", "").strip()
DRIVE_URL = os.getenv("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = os.getenv("DRIVE_CONNECTOR_KEY", "").strip()
DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"
SLOT = os.getenv("POST_SLOT", "08").strip()
RSS_URLS = [x.strip() for x in os.getenv("NEWS_RSS_URLS", "").split(",") if x.strip()]
LOG_FILE = "publication_log.json"

SLOGAN = "مهندسی رویای شما با ما"
TAGS = (
    "#اسکان_سازه #اسکان_سازه_مهر_اسپادانا #مهندس_عمران "
    "#مهندسی_عمران #نظام_مهندسی #مهندسی_ساختمان "
    "#ساختمان_سازی #عمران #معماری #ساخت_وساز"
)
SLOTS = ["08", "11", "13", "16", "19", "21"]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# مناسبت‌های ثابت شمسی؛ مناسبت‌های قمری را از منبع معتبر تأمین کنید.
SOLAR_EVENTS = {
    "01-01": "آغاز سال نو و نوروز",
    "01-02": "عید نوروز",
    "01-03": "عید نوروز",
    "01-04": "عید نوروز",
    "01-12": "روز جمهوری اسلامی ایران",
    "01-13": "روز طبیعت",
    "02-01": "روز بزرگداشت سعدی",
    "02-10": "روز ملی خلیج فارس",
    "03-14": "رحلت امام خمینی (ره)؛ تاریخ رسمی را بررسی کنید",
    "03-15": "قیام ۱۵ خرداد",
    "05-28": "سالروز درگذشت استاد شهریار؛ روز شعر و ادب فارسی",
    "06-31": "آغاز هفته دفاع مقدس",
    "07-13": "روز نیروی انتظامی؛ عنوان و تاریخ جاری بررسی شود",
    "08-13": "روز دانش‌آموز",
    "09-16": "روز دانشجو",
    "10-05": "روز ایمنی در برابر زلزله و کاهش اثرات بلایای طبیعی",
    "11-22": "پیروزی انقلاب اسلامی",
    "12-05": "روز مهندس",
    "12-15": "روز درختکاری",
}

EDUCATION = [
    ("مسیر انتقال بار در ساختمان", """
بارهای ثقلی ساختمان معمولاً از دال به تیر، از تیر به ستون و سپس به فونداسیون منتقل می‌شوند.
فونداسیون نیز نیروها را به خاک زیر پی انتقال می‌دهد.
شناخت مسیر انتقال بار، پایه درک رفتار سازه و کنترل تغییرات اجرایی است.
"""),
    ("بتن و نسبت آب به سیمان", """
نسبت آب به سیمان از عوامل مهم تعیین‌کننده مقاومت و دوام بتن است.
افزودن آب بیش از مقدار طرح اختلاط می‌تواند مقاومت و دوام بتن را کاهش دهد.
کنترل طرح اختلاط، حمل، ریختن، تراکم و عمل‌آوری بتن اهمیت زیادی دارد.
"""),
    ("نقشه‌خوانی معماری", """
برای شروع خواندن پلان، ابتدا عنوان نقشه، مقیاس، جهت شمال و محوربندی را بررسی کنید.
سپس دیوارها، بازشوها، ابعاد، ترازها و علائم قراردادی را بخوانید.
همیشه نقشه معماری را با نقشه‌های سازه و تأسیسات تطبیق دهید.
"""),
    ("متره و برآورد", """
متره یعنی اندازه‌گیری مقدار عملیات اجرایی بر اساس نقشه‌ها و مشخصات فنی.
خاک‌برداری، بتن، آرماتور، قالب‌بندی، دیوارچینی و نازک‌کاری از ردیف‌های رایج متره‌اند.
دقت در واحد اندازه‌گیری و پرت مصالح در برآورد هزینه مؤثر است.
"""),
    ("فونداسیون و خاک", """
انتخاب نوع فونداسیون به بارهای سازه، ظرفیت باربری خاک، نشست، سطح آب زیرزمینی و شرایط همسایگی وابسته است.
طراحی پی باید بر اساس گزارش ژئوتکنیک و محاسبات مهندسی انجام شود.
"""),
    ("عمل‌آوری بتن", """
عمل‌آوری بتن به حفظ رطوبت و دمای مناسب برای ادامه واکنش‌های سیمان کمک می‌کند.
روش‌های متداول شامل آب‌رسانی کنترل‌شده، پوشش مرطوب و مواد عمل‌آوری مجاز است.
مدت و روش عمل‌آوری باید با شرایط پروژه و مشخصات فنی هماهنگ باشد.
"""),
    ("تفاوت تیر و ستون", """
تیر معمولاً برای تحمل خمش و برش طراحی می‌شود.
ستون عمدتاً نیروی محوری و در بسیاری از موارد لنگر خمشی را تحمل می‌کند.
ابعاد، آرماتورگذاری و جزئیات اتصال باید با محاسبات و ضوابط طراحی هماهنگ باشند.
"""),
    ("کنترل کیفیت در کارگاه", """
کنترل کیفیت فقط به آزمایش مصالح محدود نیست.
کنترل نقشه‌های اجرایی، انطباق اجرا با نقشه، ثبت صورت‌جلسات، نظارت بر بتن‌ریزی و کنترل ابعادی نیز ضروری است.
ثبت مستندات، پیگیری مغایرت‌ها را آسان‌تر می‌کند.
"""),
    ("نمای ساختمان", """
در طراحی نما باید اقلیم، دوام مصالح، ایمنی اتصالات، عایق‌کاری، نگهداری و هماهنگی با معماری ساختمان بررسی شود.
زیبایی نما زمانی ارزشمند است که با عملکرد فنی و ایمنی همراه باشد.
"""),
    ("ایمنی کارگاه ساختمانی", """
ارزیابی خطر پیش از شروع عملیات، استفاده از تجهیزات حفاظت فردی و ایمن‌سازی لبه‌های باز و داربست‌ها ضروری است.
ایمنی باید در برنامه روزانه کارگاه دیده شود، نه فقط هنگام بازرسی.
"""),
]

FRIDAY = [
    ("معمای مهندسی جمعه", """
اگر بار سقف به تیر منتقل شود، تیر در یک سیستم متداول قاب خمشی بار را به کدام عضو منتقل می‌کند؟
الف) ستون
ب) پنجره
ج) کف‌پوش
پاسخ: ستون؛ البته مسیر دقیق انتقال بار به سیستم سازه‌ای بستگی دارد.
"""),
    ("دانستنی جمعه", """
در طراحی ساختمان فقط مقاومت مهم نیست؛ سختی، شکل‌پذیری، پایداری، دوام و کیفیت اجرا هم اهمیت دارند.
یک سازه مناسب باید در برابر شرایط بهره‌برداری و بارهای طراحی رفتار قابل‌قبولی داشته باشد.
"""),
    ("چالش نقشه‌خوانی", """
در مقیاس ۱:۱۰۰، هر یک سانتی‌متر روی نقشه برابر یک متر در واقعیت است.
این مقیاس در نقشه‌های معماری کاربرد زیادی دارد.
"""),
    ("چیستان کارگاهی", """
کدام عضو سازه‌ای معمولاً برای تحمل خمش و برش طراحی می‌شود؟
پاسخ: تیر؛ البته نیروهای وارد بر هر عضو به سیستم سازه‌ای وابسته‌اند.
"""),
]

def now():
    return datetime.now(TZ)

def jalali_date(dt=None):
    dt = dt or now()
    return jdatetime.datetime.fromgregorian(datetime=dt.replace(tzinfo=None)).strftime("%Y/%m/%d")

def event_for_day(dt):
    jd = jdatetime.date.fromgregorian(date=dt.date())
    key = f"{jd.month:02d}-{jd.day:02d}"
    return SOLAR_EVENTS.get(key)

def request_json(url, payload=None, timeout=45):
    r = requests.post(url, json=payload, timeout=timeout) if payload else requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.json()

def drive(action, file_id=None):
    if not DRIVE_URL or not DRIVE_KEY:
        raise RuntimeError("تنظیمات اتصال Google Drive ناقص است.")
    payload = {"key": DRIVE_KEY, "action": action}
    if file_id:
        payload["fileId"] = file_id
    result = request_json(DRIVE_URL, payload, 60)
    if not isinstance(result, dict) or not result.get("success"):
        raise RuntimeError(f"خطای Google Drive: {result}")
    return result.get("data", result)

def company_data():
    data = drive("get_data")
    if not isinstance(data, dict):
        raise RuntimeError("اطلاعات شرکت از Drive دریافت نشد.")
    return data

def decode_drive_file(file_id):
    data = drive("get_file", file_id)
    if isinstance(data, str):
        encoded = data
    elif isinstance(data, dict):
        encoded = data.get("content") or data.get("base64") or data.get("data")
        if isinstance(encoded, dict):
            encoded = encoded.get("content") or encoded.get("base64")
    else:
        encoded = None
    if not encoded:
        raise RuntimeError("محتوای فایل از Drive دریافت نشد.")
    if encoded.startswith("data:") and "," in encoded:
        encoded = encoded.split(",", 1)[1]
    return base64.b64decode(encoded)

def get_logo(data):
    info = data.get("logo") or {}
    file_id = info.get("fileId") or info.get("id")
    if not file_id:
        raise RuntimeError("شناسه لوگوی رسمی در اطلاعات Drive موجود نیست.")
    return decode_drive_file(file_id)

def read_log():
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            value = json.load(f)
            return value if isinstance(value, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def write_log(log):
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

def post_key():
    return f"{jalali_date()}-{SLOT}"

def shaped(text):
    return get_display(arabic_reshaper.reshape(str(text)))

def font(size):
    for p in [
        "fonts/Vazirmatn-Regular.ttf",
        "Vazirmatn-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

def create_card(title, body, logo_bytes):
    w, h = 1080, 1080
    im = Image.new("RGB", (w, h), "#f3f5f7")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 190), fill="#17365d")
    d.rectangle((0, 950, w, h), fill="#17365d")

    logo = Image.open(BytesIO(logo_bytes)).convert("RGBA")
    logo.thumbnail((150, 140))
    im.paste(logo, (40, 25), logo)

    tf, bf, ff = font(43), font(30), font(27)
    d.text((w-55, 75), shaped(title), fill="white", font=tf, anchor="rm")

    paragraphs = []
    for p in body.strip().splitlines():
        p = p.strip()
        if not p:
            paragraphs.append("")
        else:
            paragraphs.extend(textwrap.wrap(p, width=43))
    y = 235
    for line in paragraphs[:11]:
        if line:
            d.text((w-60, y), shaped(line), fill="#17202a", font=bf, anchor="ra")
        y += 55

    d.text((w-55, 1000), shaped(SLOGAN), fill="white", font=ff, anchor="rm")
    out = BytesIO()
    im.save(out, format="JPEG", quality=90)
    out.seek(0)
    return out

def fresh_news():
    for url in RSS_URLS:
        try:
            r = requests.get(url, timeout=20, headers={"User-Agent": "EskanSazehBot/1.0"})
            r.raise_for_status()
            root = ET.fromstring(r.content)
            for item in root.findall(".//item"):
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                desc = re.sub(r"<[^>]*>", " ", item.findtext("description") or "")
                desc = re.sub(r"\s+", " ", desc).strip()
                pub = (item.findtext("pubDate") or "").strip()
                if not title or not link or not pub:
                    continue
                try:
                    published = parsedate_to_datetime(pub)
                    if published.tzinfo is None:
                        published = published.replace(tzinfo=TZ)
                    age = now() - published.astimezone(TZ)
                    if age < timedelta(0) or age > timedelta(hours=48):
                        continue
                except Exception:
                    continue
                return {
                    "title": title,
                    "text": desc[:650],
                    "link": link,
                    "date": pub,
                }
        except Exception as e:
            logging.warning("RSS error %s: %s", url, e)
    return None

def pick_post(data, log):
    today_event = event_for_day(now())
    tomorrow_event = event_for_day(now() + timedelta(days=1))

    # معرفی شرکت فقط یک بار در اولین انتشار ثبت‌شده
    if not log:
        company = data.get("company") or "اسکان سازه مهر اسپادانا"
        profile = data.get("companyText") or data.get("companyDescription") or ""
        return {
            "title": "معرفی اسکان سازه مهر اسپادانا",
            "text": (
                f"{company}\n\n"
                "با ۱۸ سال تجربه در حوزه ساخت‌وساز و خدمات مهندسی، "
                "در این کانال مطالب تخصصی عمران، سازه، معماری، اجرا و پروژه‌های ساختمانی را دنبال کنید.\n\n"
                f"{str(profile)[:900]}"
            ),
        }

    if today_event:
        return {"title": f"مناسبت امروز؛ {today_event}", "text": f"امروز در تقویم شمسی ایران: {today_event}\n\nاین مناسبت را گرامی می‌داریم."}

    if tomorrow_event and SLOT == "21":
        return {"title": f"یادآوری مناسبت فردا؛ {tomorrow_event}", "text": f"فردا در تقویم شمسی ایران: {tomorrow_event}\n\nاین مناسبت را از یاد نبریم."}

    if now().weekday() == 4:
        title, body = random.choice(FRIDAY)
        return {"title": title, "text": body}

    if SLOT == "13":
        news = fresh_news()
        if news:
            return {
                "title": "خبر تازه حوزه ساختمان",
                "text": f"{news['title']}\n\n{news['text']}\n\nمنبع: {news['link']}\nتاریخ انتشار منبع: {news['date']}",
            }

    # انتخاب محتوای آموزشی بر اساس تاریخ و نوبت؛ بدون تکرار متوالی
    index = (now().timetuple().tm_yday * 6 + SLOTS.index(SLOT)) % len(EDUCATION)
    previous = log.get("last_title")
    if EDUCATION[index][0] == previous:
        index = (index + 1) % len(EDUCATION)
    title, body = EDUCATION[index]
    return {"title": title, "text": body}

def find_video(data):
    # فقط فایل‌هایی که Connector در خروجی get_data معرفی کرده باشد.
    candidates = []
    for key in ("videos", "media", "photoVideos", "photo_and_video", "files"):
        value = data.get(key)
        if isinstance(value, list):
            candidates.extend(value)
    for item in candidates:
        if not isinstance(item, dict):
            continue
        mime = str(item.get("mimeType") or item.get("mime_type") or "")
        fid = item.get("fileId") or item.get("id")
        if fid and mime.startswith("video/"):
            return fid
    return None

def bale_send(method, fields, file_field=None, file_name=None, file_bytes=None, mime=None):
    if DRY_RUN:
        logging.info("DRY RUN — پیام ارسال نشد.")
        logging.info("پیش‌نمایش:\n%s", fields.get("caption", ""))
        return {"ok": True, "dry_run": True}
    if not TOKEN or not CHANNEL:
        raise RuntimeError("BALETOKEN یا BALE_CHANNEL_ID تنظیم نشده است.")
    url = f"{BASE}{TOKEN}/{method}"
    files = None
    if file_field:
        files = {file_field: (file_name, file_bytes, mime)}
    r = requests.post(url, data=fields, files=files, timeout=120)
    r.raise_for_status()
    result = r.json()
    if not result.get("ok", result.get("success", False)):
        raise RuntimeError(f"خطای API بله: {result}")
    return result

def main():
    if SLOT not in SLOTS:
        raise RuntimeError(f"نوبت انتشار نامعتبر است: {SLOT}")

    key = post_key()
    log = read_log()
    if key in log:
        logging.info("این نوبت قبلاً پردازش شده است: %s", key)
        return

    logging.info("شروع انتشار | تاریخ شمسی: %s | نوبت: %s | DRY_RUN=%s", jalali_date(), SLOT, DRY_RUN)

    data = company_data()
    logo = get_logo(data)
    post = pick_post(data, log)

    caption = (
        f"🏗️ {post['title']}\n\n"
        f"{post['text'].strip()}\n\n"
        f"{SLOGAN}\n\n{TAGS}"
    )
    if len(caption) > 1024:
        caption = caption[:1000] + "…"

    video_id = find_video(data)
    sent_as = "photo"

    if video_id:
        try:
            video = decode_drive_file(video_id)
            if len(video) <= 8 * 1024 * 1024:
                bale_send(
                    "sendVideo",
                    {"chat_id": CHANNEL, "caption": caption},
                    "video", "eskan-video.mp4", video, "video/mp4"
                )
                sent_as = "video"
            else:
                logging.warning("ویدئو بیش از ۸ مگابایت است؛ کارت تصویری ارسال می‌شود.")
        except Exception as e:
            logging.warning("ویدئو قابل ارسال نبود؛ کارت تصویری جایگزین می‌شود: %s", e)

    if sent_as == "photo":
        card = create_card(post["title"], post["text"], logo)
        bale_send(
            "sendPhoto",
            {"chat_id": CHANNEL, "caption": caption},
            "photo", "eskan-post.jpg", card.getvalue(), "image/jpeg"
        )

    log[key] = {
        "date": jalali_date(),
        "slot": SLOT,
        "title": post["title"],
        "media": sent_as,
        "published": not DRY_RUN,
        "processed_at": now().isoformat(),
    }
    log["last_title"] = post["title"]
    write_log(log)
    logging.info("پایان اجرا؛ نوع محتوا: %s", sent_as)

if __name__ == "__main__":
    main()
