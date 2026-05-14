import asyncio
import telebot
from balethon import Client as BaleClient
from balethon.objects import Message as BaleMessage
import threading
import logging

# ==================== توکن‌های شما ====================
TELEGRAM_TOKEN = "747285534:z9kylOcrIHGG_NQVbhdIWhRMjzxcdO51pNk"
BALE_TOKEN = "747285534:ydZmyQ7GlF7bcIAh2OQ0ZW8dgrMDcvZ3F4U"

# آیدی کانال و ربات‌ها
CHANNEL_USERNAME = "kabirtrading"
TG_BOT_USERNAME = "kabirrtradingbot"
BALE_BOT_USERNAME = "trading123bot"

TARGET_TELEGRAM_CHANNEL = f"@{CHANNEL_USERNAME}"
TARGET_BALE_CHANNEL = f"@{CHANNEL_USERNAME}"
# ====================================================

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

print("🚀 در حال راه‌اندازی ربات‌ها...")
print(f"📢 کانال هدف: @{CHANNEL_USERNAME}")
print(f"🤖 ربات تلگرام: @{TG_BOT_USERNAME}")
print(f"🤖 ربات بله: @{BALE_BOT_USERNAME}")
print("="*50)

tg_bot = telebot.TeleBot(TELEGRAM_TOKEN, parse_mode=None)
bale_bot = BaleClient(BALE_TOKEN)

# ==================== بله → تلگرام ====================
@bale_bot.on_message()
async def forward_bale_to_telegram(message: BaleMessage):
    # چک میکنه پیام از کانال خودمون اومده
    if message.chat and message.chat.username != CHANNEL_USERNAME:
        return
    
    try:
        if message.text:
            tg_bot.send_message(TARGET_TELEGRAM_CHANNEL, message.text)
            print(f"✅ متن از بله به تلگرام رفت: {message.text[:50]}...")
        
        elif message.photo:
            file_id = message.photo[-1].file_id
            file_info = await bale_bot.get_file(file_id)
            downloaded = await bale_bot.download_file(file_info.file_path)
            tg_bot.send_photo(TARGET_TELEGRAM_CHANNEL, downloaded)
            print("✅ عکس از بله به تلگرام رفت")
        
        elif message.video:
            file_info = await bale_bot.get_file(message.video.file_id)
            downloaded = await bale_bot.download_file(file_info.file_path)
            tg_bot.send_video(TARGET_TELEGRAM_CHANNEL, downloaded)
            print("✅ ویدیو از بله به تلگرام رفت")
            
    except Exception as e:
        print(f"❌ خطا در ارسال بله→تلگرام: {e}")

# ==================== تلگرام → بله ====================
@tg_bot.message_handler(func=lambda message: True)
def forward_telegram_to_bale(message):
    # چک میکنه پیام از کانال خودمون اومده
    if message.chat.username != CHANNEL_USERNAME:
        return
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        if message.text:
            loop.run_until_complete(
                bale_bot.send_message(TARGET_BALE_CHANNEL, message.text)
            )
            print(f"✅ متن از تلگرام به بله رفت: {message.text[:50]}...")
        
        elif message.photo:
            file_id = message.photo[-1].file_id
            file_info = tg_bot.get_file(file_id)
            downloaded = tg_bot.download_file(file_info.file_path)
            loop.run_until_complete(
                bale_bot.send_photo(TARGET_BALE_CHANNEL, downloaded)
            )
            print("✅ عکس از تلگرام به بله رفت")
        
        elif message.video:
            file_info = tg_bot.get_file(message.video.file_id)
            downloaded = tg_bot.download_file(file_info.file_path)
            loop.run_until_complete(
                bale_bot.send_video(TARGET_BALE_CHANNEL, downloaded)
            )
            print("✅ ویدیو از تلگرام به بله رفت")
            
    except Exception as e:
        print(f"❌ خطا در ارسال تلگرام→بله: {e}")
    finally:
        loop.close()

# ==================== اجرا ====================
def run_both():
    print("🟢 ربات‌ها با موفقیت راه‌اندازی شدند!")
    print("🔄 در حال گوش دادن به پیام‌ها...")
    print("💡 هر پیامی در هر کانال بزنی، توی کانال دیگه هم منتشر میشه")
    print("="*50)
    
    loop = asyncio.get_event_loop()
    bale_task = loop.create_task(bale_bot.run())
    
    def run_tg():
        try:
            tg_bot.infinity_polling(timeout=10, long_polling_timeout=5)
        except Exception as e:
            print(f"❌ خطا در ربات تلگرام: {e}")
    
    tg_thread = threading.Thread(target=run_tg, daemon=True)
    tg_thread.start()
    
    try:
        loop.run_forever()
    except KeyboardInterrupt:
        print("\n🛑 در حال خروج از ربات...")
        bale_task.cancel()

if __name__ == "__main__":
    run_both()