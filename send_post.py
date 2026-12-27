import os
import requests

TOKEN = os.environ["BALETOKEN"]

CHAT_ID = "@eskansazemehrespadana"

url = f"https://tapi.bale.ai/bot{TOKEN}/sendMessage"

data = {
    "chat_id": CHAT_ID,
    "text": "سلام! ربات اسکان سازه مهر اسپادانا با موفقیت فعال شد. ✅"
}

response = requests.post(url, json=data, timeout=30)

print("Status:", response.status_code)
print("Response:", response.text)

response.raise_for_status()

result = response.json()

if not result.get("ok"):
    raise Exception(f"Bale API error: {result}")
