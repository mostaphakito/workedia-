import os
import yt_dlp
import requests

VIDEO_URL = os.getenv("VIDEO_URL")
CHAT_ID = os.getenv("CHAT_ID")
BOT_TOKEN = os.getenv("BOT_TOKEN")
COOKIES_CONTENT = os.getenv("YOUTUBE_COOKIES")

# تنظيف الرابط من أي إضافات تسبب مشاكل
if VIDEO_URL:
    VIDEO_URL = VIDEO_URL.split('?')[0]

def send_telegram_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"Telegram Error: {e}")

def upload_to_gofile(file_path):
    print("Uploading to GoFile...")
    try:
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post('https://upload.gofile.io/uploadFile', files=files)
            data = response.json()
            if data['status'] == 'ok':
                return data['data']['downloadPage']
            else:
                print("GoFile Error:", data)
                return None
    except Exception as e:
        print("Upload Exception:", e)
        return None

def process_video():
    send_telegram_message(CHAT_ID, "⏳ تم استلام طلبك. جاري التحميل والمعالجة...")
    
    cookies_file = 'cookies.txt'
    if COOKIES_CONTENT:
        with open(cookies_file, 'w', encoding='utf-8') as f:
            f.write(COOKIES_CONTENT)
    
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': 'video.mp4',
        'merge_output_format': 'mp4',
        'quiet': True,
        'no_warnings': True,
        'nocheckcertificate': True,
        'cookiefile': cookies_file if COOKIES_CONTENT else None,
        # التمويه كمتصفح ويب حقيقي
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        },
        # الاعتماد على متصفح الويب لأنه يطابق الكوكيز
        'extractor_args': {
            'youtube': {
                'player_client': ['web', 'mweb'],
                'player_skip': ['configs'],
            }
        }
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([VIDEO_URL])
            
        file_size = os.path.getsize("video.mp4") / (1024 * 1024)
        print(f"Download complete. Size: {file_size:.2f} MB")
        
        if file_size < 50:
            send_telegram_message(CHAT_ID, "✅ تم الانتهاء. جاري الإرسال...")
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
            with open("video.mp4", "rb") as video:
                requests.post(url, data={"chat_id": CHAT_ID, "supports_streaming": True}, files={"video": video})
        else:
            send_telegram_message(CHAT_ID, f"✅ تم الانتهاء (الحجم: {file_size:.2f} ميجا). جاري الرفع...")
            download_link = upload_to_gofile("video.mp4")
            
            if download_link:
                msg = f"🎬 **الفيديو جاهز!**\n\nالحجم: {file_size:.2f} ميجا\n\n[اضغط هنا للتحميل المباشر]({download_link})"
                send_telegram_message(CHAT_ID, msg)
            else:
                send_telegram_message(CHAT_ID, "❌ فشل رفع الملف للسيرفر.")
                
    except Exception as e:
        print("Error:", e)
        send_telegram_message(CHAT_ID, f"❌ حدث خطأ:\n`{str(e)[:150]}`")

if __name__ == "__main__":
    if VIDEO_URL and CHAT_ID and BOT_TOKEN:
        process_video()
    else:
        print("Missing environment variables")
