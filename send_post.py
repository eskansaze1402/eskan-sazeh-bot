import os
import sys
import json
import base64
import requests
from datetime import datetime, timezone

# ==================================================
# ESKAN SAZEH MEHR ESPADANA
# Content Publisher for Bale
# ==================================================

TIMEZONE = "Asia/Tehran"

BALE_API = "https://tapi.bale.ai/bot"
OPENAI_API = "https://api.openai.com/v1/responses"

BALE_CHANNEL = os.getenv(
    "BALE_CHANNEL",
    "@eskansazemehrespadana"
)

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"

# ==================================================
# FIXED BRAND IDENTITY
# ==================================================

COMPANY_SLOGAN = "مهندسی رویای شما با ما"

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

# ==================================================
# PUBLICATION SCHEDULE
# ==================================================

SLOTS = {
    "08": "معرفی شرکت و پیام تخصصی روز",
    "11": "آموزش عمران و ساختمان",
    "13": "نکته کاربردی مهندسی و اجرای ساختمان",
    "16": "معرفی بزرگان مهندسی و معماری",
    "19": "آموزش سازه، بتن و نقشه‌خوانی",
    "21": "معماری و دانستنی‌های مهندسی"
}

# ==================================================
# ENVIRONMENT VARIABLES
# ==================================================

def get_secret(name):
    value = os.getenv(name, "").strip()

    if not value:
        raise RuntimeError(
            f"Missing GitHub Secret: {name}"
        )

    return value


BALE_TOKEN = get_secret("BALETOKEN")
OPENAI_KEY = get_secret("OPENAI_API_KEY")
DRIVE_URL = get_secret("DRIVE_WEB_APP_URL")
DRIVE_KEY = get_secret("DRIVE_CONNECTOR_KEY")

if not DRIVE_URL.startswith("https://"):
    raise RuntimeError("Invalid Google Drive Web App URL")


# ==================================================
# GOOGLE DRIVE CONNECTOR
# ==================================================

def drive_request(payload):

    response = requests.post(
        DRIVE_URL,
        json={
            "key": DRIVE_KEY,
            **payload
        },
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("success"):
        raise RuntimeError(
            "Google Drive Error: "
            + str(result.get("error", "Unknown error"))
        )

    return result.get("data", {})


def get_company_data():

    data = drive_request({
        "action": "get_data"
    })

    company = data.get("company", "")
    projects = data.get("projectsText", "")

    if not company:
        raise RuntimeError(
            "Company information is empty."
        )

    return data, company, projects


# ==================================================
# OPENAI CONTENT GENERATION
# ==================================================

def generate_post(company, projects, topic):

    prompt = f"""
تو مدیر محتوای تخصصی شرکت ساختمانی
اسکان سازه مهر اسپادانا هستی.

شعار شرکت:
{COMPANY_SLOGAN}

اطلاعات رسمی شرکت:
{company}

اطلاعات پروژه‌ها:
{projects}

موضوع پست:
{topic}

دستورالعمل:

1. فارسی روان و حرفه‌ای بنویس.
2. محتوا دقیق و کاربردی باشد.
3. مطالب آموزشی مرحله‌به‌مرحله باشند.
4. از اطلاعات ساختگی استفاده نکن.
5. از ادعاهای غیرواقعی تبلیغاتی پرهیز کن.
6. برای مخاطب عمومی و مهندسان قابل فهم باشد.
7. عنوان مناسب و جذاب داشته باشد.
8. منابع نامطمئن را به‌عنوان منبع قطعی معرفی نکن.
9. در پایان شعار شرکت را بیاور.
10. متن مناسب انتشار در کانال بله باشد.

فقط متن نهایی پست را تولید کن.
"""

    response = requests.post(
        OPENAI_API,
        headers={
            "Authorization": f"Bearer {OPENAI_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": os.getenv(
                "OPENAI_TEXT_MODEL",
                "gpt-6.3-astra"
            ),
            "input": prompt,
            "max_output_tokens": 1000
        },
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    output_text = result.get("output_text", "")

    if not output_text:

        for item in result.get("output", []):

            for content in item.get("content", []):

                if content.get("type") == "output_text":

                    output_text += content.get("text", "")

    if not output_text.strip():

        raise RuntimeError(
            "OpenAI generated an empty response."
        )

    return output_text.strip()


# ==================================================
# COMPANY LOGO
# ==================================================

def get_logo_file(data):

    logo = data.get("logo") or {}

    file_id = logo.get("fileId")

    if not file_id:

        raise RuntimeError(
            "Company logo was not found."
        )

    result = drive_request({
        "action": "get_file",
        "fileId": file_id
    })

    encoded = (
        result.get("base64")
        or result.get("contentBase64")
        or result.get("data")
    )

    if isinstance(encoded, dict):

        encoded = (
            encoded.get("base64")
            or encoded.get("contentBase64")
        )

    if not encoded:

        raise RuntimeError(
            "Logo content was not returned."
        )

    image_bytes = base64.b64decode(encoded)

    if not image_bytes:

        raise RuntimeError(
            "Logo file is empty."
        )

    mime_type = (
        result.get("mimeType")
        or result.get("mime_type")
        or "image/png"
    )

    extension = (
        "jpg"
        if "jpeg" in mime_type.lower()
        else "png"
    )

    return image_bytes, extension


# ==================================================
# BRANDING
# ==================================================

def finalize_post(text):

    text = text.strip()

    if COMPANY_SLOGAN not in text:

        text += "\n\n" + COMPANY_SLOGAN

    text += "\n\n" + HASHTAGS.strip()

    return text


# ==================================================
# BALE PHOTO PUBLISHING
# ==================================================

def publish_photo(text, image_bytes, extension):

    url = (
        f"{BALE_API}{BALE_TOKEN}/sendPhoto"
    )

    response = requests.post(
        url,
        data={
            "chat_id": BALE_CHANNEL,
            "caption": text
        },
        files={
            "photo": (
                f"eskan-sazeh-logo.{extension}",
                image_bytes,
                "image/png"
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
            "Bale publishing error: "
            + json.dumps(
                result,
                ensure_ascii=False
            )
        )

    return result


# ==================================================
# TIME SLOT
# ==================================================

def get_slot():

    manual_slot = os.getenv(
        "POST_SLOT",
        ""
    ).strip()

    if manual_slot in SLOTS:

        return manual_slot

    now = datetime.now(timezone.utc)

    utc_slots = {
        "04": "08",
        "07": "11",
        "09": "13",
        "12": "16",
        "15": "19",
        "17": "21"
    }

    return utc_slots.get(
        now.strftime("%H")
    )


# ==================================================
# MAIN PUBLISHING PROCESS
# ==================================================

def main():

    print("=" * 50)

    print(
        "ESKAN SAZEH MEHR ESPADANA"
    )

    print(
        "BALE AUTOMATIC CONTENT SYSTEM"
    )

    print("=" * 50)

    slot = get_slot()

    if not slot:

        raise RuntimeError(
            "Publication time could not be determined."
        )

    print("Selected slot:", slot)

    print("Topic:", SLOTS[slot])

    print("Dry run:", DRY_RUN)

    # STEP 1: GET COMPANY INFORMATION

    print("\nConnecting to Google Drive...")

    data, company, projects = get_company_data()

    print("Company information received.")

    # STEP 2: GENERATE CONTENT

    print("\nGenerating content...")

    post = generate_post(
        company,
        projects,SLOTS[slot]
    )

    post = finalize_post(post)

    print("\nGenerated content:")

    print(post)

    # STEP 3: GET COMPANY LOGO

    print("\nRetrieving official company logo...")

    logo_bytes, extension = get_logo_file(data)

    print("Official logo received.")

    # STEP 4: TEST OR PUBLISH

    if DRY_RUN:

        print("\n" + "=" * 50)

        print("TEST COMPLETED SUCCESSFULLY")

        print("No message was sent to Bale.")

        print("=" * 50)

        return

    print("\nPublishing to Bale...")

    result = publish_photo(
        post,
        logo_bytes,
        extension
    )

    print("\nPublication successful.")

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        )
    )


# ==================================================
# EXECUTION
# ==================================================

if __name__ == "__main__":

    try:

        main()

    except Exception as error:

        print("\nSYSTEM ERROR:")

        print(str(error))

        sys.exit(1)
