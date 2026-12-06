import os
import yt_dlp
import requests

VIDEO_URL = os.getenv("VIDEO_URL")
CHAT_ID = os.getenv("CHAT_ID")
BOT_TOKEN = os.getenv("BOT_TOKEN")
COOKIES_CONTENT = os.getenv("YOUTUBE_COOKIES")

if VIDEO_URL:
    VIDEO_URL = VIDEO_URL.split('?')[0]

def send_telegram_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"Telegram Error: {e}")

def process_video():
    send_telegram_message(CHAT_ID, "⏳ جاري التحميل عبر PO Token...")

    cookies_file = 'cookies.txt'
    if COOKIES_CONTENT:
        with open(cookies_file, 'w', encoding='utf-8') as f:
            f.write(COOKIES_CONTENT)

    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': 'video.mp4',
        'merge_output_format': 'mp4',
        'quiet': False,
        'verbose': True,
        'nocheckcertificate': True,
        'cookiefile': cookies_file if COOKIES_CONTENT else None,
        # تفعيل PO Token Provider
        'extractor_args': {
            'youtubepot-bgutilhttp': {
                'base_url': ['http://localhost:4416']
            }
        },
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        },
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([VIDEO_URL])

        file_size = os.path.getsize("video.mp4") / (1024 * 1024)
        print(f"✅ Downloaded: {file_size:.2f} MB")

        if file_size < 50:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
            with open("video.mp4", "rb") as video:
                requests.post(url, data={"chat_id": CHAT_ID, "supports_streaming": True}, files={"video": video})
            send_telegram_message(CHAT_ID, "✅ تم الإرسال!")
        else:
            # رفع على GoFile
            with open("video.mp4", 'rb') as f:
                resp = requests.post('https://upload.gofile.io/uploadFile', files={'file': f})
                data = resp.json()
                if data['status'] == 'ok':
                    link = data['data']['downloadPage']
                    send_telegram_message(CHAT_ID, f"🎬 **جاهز!** ({file_size:.1f} MB)\n\n[تحميل مباشر]({link})")
                else:
                    send_telegram_message(CHAT_ID, "❌ فشل الرفع.")

    except Exception as e:
        print(f"ERROR: {e}")
        send_telegram_message(CHAT_ID, f"❌ خطأ:\n`{str(e)[:200]}`")

if __name__ == "__main__":
    process_video()
