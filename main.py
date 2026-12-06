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
    # قائمة بسيرفرات Cobalt العامة التي قد تعمل
    instances = [
        "https://cobalt-api.kwiatekmiki.com",
        "https://co.eepy.today",
        "https://cobalt-backend.canine.tools",
        "https://api.cobalt.best",
        "https://cobalt-api.ayo.tf",
    ]
    
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    data = {
        "url": video_url,
        "videoQuality": "1080"
    }
    
    for api_url in instances:
        print(f"Trying: {api_url}")
        try:
            response = requests.post(api_url, headers=headers, json=data, timeout=30)
            if response.status_code == 200:
                res_data = response.json()
                status = res_data.get("status")
                
                if status in ["tunnel", "redirect"]:
                    print(f"✅ Success with {api_url}")
                    return res_data.get("url")
                elif status == "picker":
                    picker = res_data.get("picker", [])
                    if picker:
                        print(f"✅ Success (picker) with {api_url}")
                        return picker[0].get("url")
            print(f"❌ {api_url}: {response.status_code} - {response.text[:100]}")
        except Exception as e:
            print(f"❌ {api_url}: Exception - {str(e)[:80]}")
    
    return None

def process_video():
    send_telegram_message(CHAT_ID, "⏳ تم استلام طلبك. جاري استخراج رابط التحميل...")
    
    download_link = download_via_cobalt(VIDEO_URL)
    
    if download_link:
        msg = f"🎬 **الفيديو جاهز!**\n\n[اضغط هنا للتحميل المباشر]({download_link})\n\n*(ملاحظة: الرابط يعمل لمدة محدودة، يرجى التحميل الآن)*"
        send_telegram_message(CHAT_ID, msg)
    else:
        send_telegram_message(CHAT_ID, "❌ فشل التحميل من جميع السيرفرات. قد يكون الرابط محمياً أو غير مدعوم.")

if __name__ == "__main__":
    if VIDEO_URL and CHAT_ID and BOT_TOKEN:
        process_video()
    else:
        print("Missing environment variables")
