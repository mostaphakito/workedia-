import os
import requests

VIDEO_URL = os.getenv("VIDEO_URL")
CHAT_ID = os.getenv("CHAT_ID")
BOT_TOKEN = os.getenv("BOT_TOKEN")

if VIDEO_URL:
    VIDEO_URL = VIDEO_URL.split('?')[0]

def send_telegram_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown", "disable_web_page_preview": True}
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"Telegram Error: {e}")

def download_via_cobalt(video_url):
    print("Connecting to Local Cobalt API...")
    # استخدام السيرفر المحلي الذي سنشغله في GitHub Action
    api_url = "http://localhost:9000/"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    data = {
        "url": video_url,
        "videoQuality": "1080" # يمكنك تغييرها إلى "max" لأعلى جودة
    }
    try:
        response = requests.post(api_url, headers=headers, json=data, timeout=60)
        if response.status_code == 200:
            res_data = response.json()
            # Cobalt يعيد رابطاً مباشراً (tunnel أو redirect)
            if res_data.get("status") in ["tunnel", "redirect"]:
                return res_data.get("url")
            elif res_data.get("status") == "picker":
                # في حال كان الفيديو يحتوي على عدة ملفات (نادراً)
                return res_data.get("picker")[0].get("url") if res_data.get("picker") else None
        
        print(f"Cobalt Error: {response.status_code} - {response.text}")
        return None
    except Exception as e:
        print(f"Cobalt Exception: {e}")
        return None

def process_video():
    send_telegram_message(CHAT_ID, "⏳ تم استلام طلبك. جاري استخراج رابط التحميل...")
    
    download_link = download_via_cobalt(VIDEO_URL)
    
    if download_link:
        msg = f"🎬 **الفيديو جاهز!**\n\n[اضغط هنا للتحميل المباشر]({download_link})\n\n*(ملاحظة: الرابط يعمل لمدة محدودة، يرجى التحميل الآن)*"
        send_telegram_message(CHAT_ID, msg)
    else:
        send_telegram_message(CHAT_ID, "❌ فشل التحميل. قد يكون الرابط محمياً أو غير مدعوم.")

if __name__ == "__main__":
    if VIDEO_URL and CHAT_ID and BOT_TOKEN:
        process_video()
    else:
        print("Missing environment variables")
