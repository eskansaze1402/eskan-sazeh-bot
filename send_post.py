
import os
import re
import requests

# -------------------------------
# 1. Read and clean secrets
# -------------------------------

def get_secret(name):
    value = os.environ.get(name, "")
    value = re.sub(r"\s+", "", value)

    if not value:
        raise ValueError(f"Missing GitHub Secret: {name}")

    return value


OPENAI_API_KEY = get_secret("OPENAI_API_KEY")
BALETOKEN = get_secret("BALETOKEN")
DRIVE_URL = os.environ.get("DRIVE_WEB_APP_URL", "").strip()
DRIVE_KEY = get_secret("DRIVE_CONNECTOR_KEY")

if not DRIVE_URL.startswith("https://"):
    raise ValueError("Invalid DRIVE_WEB_APP_URL")

# -------------------------------
# 2. Read company information
# -------------------------------

drive_response = requests.post(
    DRIVE_URL,
    json={"key": DRIVE_KEY},
    timeout=40
)

drive_response.raise_for_status()
drive_data = drive_response.json()

if not drive_data.get("success"):
    raise Exception(
        "Google Drive error: " +
        str(drive_data.get("error", "Unknown error"))
    )

company_text = drive_data.get("company", "")
project_text = drive_data.get("projects", "")

if not company_text:
    raise Exception("Company information is empty")

# -------------------------------
# 3. Generate Persian content
# -------------------------------

prompt = f"""
تو دستیار تولید محتوای حرفه‌ای شرکت مهندسی و ساختمانی
اسکان سازه مهر اسپادانا هستی.

اطلاعات شرکت:
{company_text}

اطلاعات پروژه‌ها:
{project_text}

یک پست فارسی حرفه‌ای برای کانال بله تولید کن.

موضوع پست:
یک نکته آموزشی کاربردی در مهندسی عمران و ساختمان.

قوانین:
- متن دقیق، مفید و قابل فهم باشد.
- از اطلاعات واقعی شرکت استفاده کن.
- اطلاعات پروژه‌ای را جعل نکن.
- از ادعاهای فنی تأییدنشده خودداری کن.
- متن کوتاه و مناسب کانال باشد.
- از ایموجی محدود و حرفه‌ای استفاده کن.
- در پایان نام شرکت و شعار آن را بیاور.
- فقط متن نهایی پست را برگردان.
"""

openai_response = requests.post(
    "https://api.openai.com/v1/responses",
    headers={
        "Authorization": "Bearer " + OPENAI_API_KEY,
        "Content-Type": "application/json"
    },
    json={
        "model": "gpt-6-luna",
        "input": prompt,
        "max_output_tokens": 700
    },
    timeout=90
)

if not openai_response.ok:
    raise Exception(
        "OpenAI error: " +
        str(openai_response.status_code) +
        " - " + openai_response.text[:1000]
    )

result = openai_response.json()

# Extract generated text
post_text = ""

for item in result.get("output", []):
    for content in item.get("content", []):
        if content.get("type") == "output_text":
            post_text += content.get("text", "")

post_text = post_text.strip()

if not post_text:
    raise Exception("OpenAI returned empty text")

# -------------------------------
# 4. Send post to Bale
# -------------------------------

bale_url = (
    f"https://tapi.bale.ai/bot{BALETOKEN}/sendMessage"
)

bale_response = requests.post(
    bale_url,
    json={
        "chat_id": "@eskansazemehrespadana",
        "text": post_text
    },
    timeout=40
)

bale_response.raise_for_status()

bale_result = bale_response.json()

if not bale_result.get("ok"):
    raise Exception("Bale error: " + str(bale_result))

print("SUCCESS: Post sent to Bale.")
