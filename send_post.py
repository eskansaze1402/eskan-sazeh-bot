import os
import re
import sys
import json
import base64
import requests
from datetime import datetime, timezone

# ---------------- CONFIG ----------------

TIMEZONE = "Asia/Tehran"
BALE_API = "https://tapi.bale.ai/bot"
OPENAI_API = "https://api.openai.com/v1/responses"

BALE_CHANNEL = os.getenv(
    "BALE_CHANNEL",
    "@eskansazemehrespadana"
)

DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"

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

# ---------------- SECRETS ----------------

def secret(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"GitHub Secret is missing: {name}")
    return value


BALE_TOKEN = secret("BALETOKEN")
OPENAI_KEY = secret("OPENAI_API_KEY")
DRIVE_URL = secret("DRIVE_WEB_APP_URL")
DRIVE_KEY = secret("DRIVE_CONNECTOR_KEY")

# ---------------- GOOGLE DRIVE ----------------

def drive_request(payload):
    response = requests.post(
        DRIVE_URL,
        json={"key": DRIVE_KEY, **payload},
        timeout=60
    )
    response.raise_for_status()

    result = response.json()

    if not result.get("success"):
        raise RuntimeError(
            "Google Drive error: " + str(result.get("error"))
        )

    return result.get("data", {})


def get_company_data():
    data = drive_request({"action": "get_data"})

    company = data.get("company", "")
    projects = data.get("projectsText", "")

    if not company:
        raise RuntimeError(
            "Company information was not received from Google Drive."
        )

    return data, company, projects


# ---------------- OPENAI TEXT ----------------

def generate_post(company, projects, slot):
    prompt = f"""
تو نویسنده و مدیر محتوای تخصصی شرکت ساختمانی
«اسکان سازه مهر اسپادانا» هستی.

شعار شرکت:
مهندسی رویای شما با ما

اطلاعات رسمی شرکت:
{company}

اطلاعات پروژه‌ها:
{projects}

موضوع این نوبت انتشار:
{slot}

قوانین:
1. فقط اطلاعات معتبر و قابل اتکا بنویس.
2. مطلب آموزشی باید ساده، دقیق و کاربردی باشد.
3. از ادعاهای تبلیغاتی غیرواقعی خودداری کن.
4. متن فارسی روان و مناسب کانال بله باشد.
5. عنوان جذاب و متن منظم داشته باش.
6. در پایان، شعار شرکت را درج کن.
7. هشتگ‌های ثابت شرکت را در انتهای متن قرار بده.
8. اگر اطلاعات کافی نیست، مطلب عمومی و آموزشی بنویس.
9. خبر روز یا مناسبت تأییدنشده جعل نکن.

متن نهایی پست را تولید کن.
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
            "max_output_tokens": 900
        },
        timeout=120
    )

    response.raise_for_status()
    result = response.json()

    text = result.get("output_text", "")

    if not text:
        for item in result.get("output", []):
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    text += content.get("text", "")

    if not text.strip():
        raise RuntimeError("OpenAI returned an empty response.")

    return text.strip()


# ---------------- LOGO ----------------

def get_logo_file(data):
    logo = data.get("logo") or {}
    file_id = logo.get("fileId")

    if not file_id:
        raise RuntimeError(
            "Official company logo was not found. Publishing stopped."
        )

    result = drive_request({
        "action": "get_file",
        "fileId": file_id
    })

    # Supports common base64 field names.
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
            "Logo file content was not returned by Drive."
        )

    try:
        image_bytes = base64.b6
