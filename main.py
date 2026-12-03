import os
import yt_dlp
import requests

VIDEO_URL = os.getenv("VIDEO_URL")
CHAT_ID = os.getenv("CHAT_ID")
BOT_TOKEN = os.getenv("BOT_TOKEN")

def send_telegram_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    requests.post(url, json=payload)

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
    send_telegram_message(CHAT_ID, "⏳ تم استلام طلبك. جاري التحميل...")
    
    # إعدادات التحميل + خدعة تخطي حماية يوتيوب (player_client)
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': 'video.mp4',
        'merge_output_format': 'mp4',
        'quiet': True,
        'no_warnings': True,
        'nocheckcertificate': True,
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'ios', 'tv', 'mweb'],
                'player_skip': ['web', 'web_safari']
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
                send_telegram_message(CHAT_ID, "❌ فشل رفع الملف للسيرفر. جرب فيديو أقصر.")
                
    except Exception as e:
        print("Error:", e)
        send_telegram_message(CHAT_ID, f"❌ حدث خطأ:\n`{str(e)[:100]}`")

if __name__ == "__main__":
    if VIDEO_URL and CHAT_ID and BOT_TOKEN:
        process_video()
    else:
        print("Missing environment variables")
