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
    send_telegram_message(CHAT_ID, "⏳ جاري التحميل...")

    cookies_file = 'cookies.txt'
    if COOKIES_CONTENT:
        with open(cookies_file, 'w', encoding='utf-8') as f:
            f.write(COOKIES_CONTENT)

    ydl_opts = {
        # صيغة مرنة: أي فيديو + أي صوت، أو أفضل ملف جاهز
        'format': 'bv*+ba/b',
        'outtmpl': 'video.%(ext)s',
        'merge_output_format': 'mp4',
        'quiet': False,
        'verbose': True,
        'nocheckcertificate': True,
        'cookiefile': cookies_file if COOKIES_CONTENT else None,
        'extractor_args': {
            'youtube': {
                # tv و tv_embedded يعملان بدون n-challenge
                'player_client': ['tv', 'tv_embedded', 'web'],
            },
            'youtubepot-bgutilhttp': {
                'base_url': ['http://localhost:4416']
            },
        },
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(VIDEO_URL, download=True)
            filename = ydl.prepare_filename(info)
            # بعد الدمج قد يتغير الامتداد
            if not os.path.exists(filename):
                base = os.path.splitext(filename)[0]
                for ext in ['.mp4', '.mkv', '.webm']:
                    if os.path.exists(base + ext):
                        filename = base + ext
                        break

        file_size = os.path.getsize(filename) / (1024 * 1024)
        print(f"✅ Downloaded: {filename} ({file_size:.2f} MB)")

        if file_size < 50:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
            with open(filename, "rb") as video:
                requests.post(url, data={"chat_id": CHAT_ID, "supports_streaming": True}, files={"video": video})
            send_telegram_message(CHAT_ID, "✅ تم الإرسال!")
        else:
            with open(filename, 'rb') as f:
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
