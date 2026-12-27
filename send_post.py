
import os
import requests

BALE_TOKEN = os.environ["BALETOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
DRIVE_URL = os.environ["DRIVE_WEB_APP_URL"]
DRIVE_KEY = os.environ["DRIVE_CONNECTOR_KEY"]

CHAT_ID = "@eskansazemehrespadana"


def get_company_data():
    response = requests.post(
        DRIVE_URL,
        json={"key": DRIVE_KEY},
        timeout=60
    )
    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise Exception("Google Drive error: " + str(data.get("error")))

    return data


def generate_post(company_data):
    prompt = f"""
اطلاعات واقعی شرکت:
{company_data['company']}

اطلاعات پروژه‌های شرکت:
{company_data['projects']}

یک پست فارسی حرفه‌ای و جذاب برای کانال بله شرکت
«اسکان سازه مهر اسپادانا» بنویس.

موضوع پست: معرفی شرکت و خدمات مهندسی و ساختمانی.

قوانین:
- فقط از اطلاعات ارائه‌شده استفاده کن.
- هیچ پروژه، عدد، سابقه یا خدمتی را اختراع نکن.
- متن کوتاه، روان و حرفه‌ای باشد.
- از ایموجی محدود و مناسب استفاده کن.
- در پایان یک دعوت کوتاه برای دنبال کردن کانال بنویس.
"""

    response = requests.post(
        "https://api.openai.com/v1/responses",
        headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gpt-6-luna",
            "input": prompt
        },
        timeout=90
    )

    response.raise_for_status()
    result = response.json()

    texts = []

    for item in result.get("output", []):
        if item.get("type") == "message":
            for content in item.get("content", []):
                if content.get("type") == "output_text":
                    texts.append(content.get("text", ""))

    post_text = "\n".join(texts).strip()

    if not post_text:
        raise Exception("OpenAI returned an empty post.")

    return post_text


def send_to_bale(message):
    url = f"https://tapi.bale.ai/bot{BALE_TOKEN}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": CHAT_ID,
            "text": message
        },
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if not result.get("ok"):
        raise Exception("Bale API error: " + str(result))

    print("Post successfully sent to Bale.")


if __name__ == "__main__":
    print("Reading company information from Google Drive...")
    company_data = get_company_data()

    print("Generating a professional post...")
    post = generate_post(company_data)

    print("Sending post to Bale...")
    send_to_bale(post)
