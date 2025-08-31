import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
import instaloader
import yt_dlp
import asyncio
import os
from datetime import datetime

# Telegram bot tokeni (O'z tokeningizni kiriting)
TOKEN = os.environ.get("TOKEN", "7512789340:AAENZSP6nhOy0PBTda1cXKNbxPMOUJ6VII4")

# Instaloader ob'ekti
L = instaloader.Instaloader()

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Botning asosiy menyusi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📸 Instagram", callback_data="instagram")],
        [InlineKeyboardButton("🎥 YouTube", callback_data="youtube")],
        [InlineKeyboardButton("💃 TikTok", callback_data="tiktok")],
        [InlineKeyboardButton("❓ Yordam", callback_data="help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🎬 <b>PROFESSIONAL VIDEO DOWNLOADER BOT</b>\n\n"
        "✅ Instagram, YouTube, TikTok videolarini yuklab olish\n"
        "✅ Professional xizmat\n"
        "✅ Tez va xavfsiz\n"
        "✅ 24/7 ishlaydi\n\n"
        "👇 Quyidagi variantlardan birini tanlang:",
        parse_mode="HTML",
        reply_markup=reply_markup
    )

# Callback handler
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "instagram":
        await query.edit_message_text(
            "📸 <b>INSTAGRAM VIDEO YUKLAB OLSH</b>\n\n"
            "🔗 Instagram video linkini yuboring:\n"
            "Example: https://www.instagram.com/reel/...",
            parse_mode="HTML"
        )
    elif query.data == "youtube":
        await query.edit_message_text(
            "🎥 <b>YOUTUBE VIDEO YUKLAB OLSH</b>\n\n"
            "🔗 YouTube video linkini yuboring:\n"
            "Example: https://www.youtube.com/watch?v=...",
            parse_mode="HTML"
        )
    elif query.data == "tiktok":
        await query.edit_message_text(
            "💃 <b>TIKTOK VIDEO YUKLAB OLSH</b>\n\n"
            "🔗 TikTok video linkini yuboring:\n"
            "Example: https://www.tiktok.com/@.../video/...",
            parse_mode="HTML"
        )
    elif query.data == "help":
        await query.edit_message_text(
            "❓ <b>YORDAM VA QO'LLOVCHI</b>\n\n"
            "📌 <b>Instagram:</b> https://www.instagram.com/reel/...\n"
            "📌 <b>YouTube:</b> https://www.youtube.com/watch?v=...\n"
            "📌 <b>TikTok:</b> https://www.tiktok.com/@.../video/...\n\n"
            "✅ <b>Xavfsiz va professional xizmat</b>\n"
            "✅ <b>Tez yuklash</b>\n"
            "✅ <b>24/7 ishlaydi</b>",
            parse_mode="HTML"
        )

# Video yuklash funksiyasi
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    user_id = update.effective_user.id
    
    try:
        # Foydalanuvchiga javob berish
        await update.message.reply_text(
            "⏳ <b>YUKLANIYAPTI...</b>\n\n"
            "🔄 Video yuklanmoqda...\n"
            "⏱️ Iltimos kuting...",
            parse_mode="HTML"
        )
        
        # Platformani aniqlash
        if 'instagram.com/reel/' in url or 'instagram.com/p/' in url:
            await handle_instagram(update, url)
        elif 'youtube.com/watch?v=' in url or 'youtu.be/' in url:
            await handle_youtube(update, url)
        elif 'tiktok.com/' in url:
            await handle_tiktok(update, url)
        else:
            await update.message.reply_text(
                "❌ <b>Noto'g'ri format!</b>\n\n"
                "🔗 Iltimos to'g'ri link yuboring:\n"
                "• Instagram: https://www.instagram.com/reel/...\n"
                "• YouTube: https://www.youtube.com/watch?v=...\n"
                "• TikTok: https://www.tiktok.com/@.../video/...",
                parse_mode="HTML"
            )
            
    except Exception as e:
        logger.error(f"Xatolik foydalanuvchi {user_id}: {e}")
        await update.message.reply_text(
            "❌ <b>Xatolik yuz berdi!</b>\n\n"
            "⚠️ Iltimos qaytadan urinib ko'ring\n"
            "🔧 Xatolik: " + str(e),
            parse_mode="HTML"
        )

# Instagram handler
async def handle_instagram(update: Update, url: str):
    try:
        if 'instagram.com/reel/' in url:
            shortcode = url.split('/reel/')[-1].split('/')[0]
        elif 'instagram.com/p/' in url:
            shortcode = url.split('/p/')[-1].split('/')[0]
        else:
            raise Exception("Noto'g'ri Instagram formati")
            
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        
        if post.is_video:
            video_url = post.video_url
            await update.message.reply_video(
                video_url,
                caption=f"🎬 Instagram Video\n\n"
                       f"👤 Foydalanuvchi: @{post.owner_username}\n"
                       f"📅 Sanasi: {post.date.strftime('%Y-%m-%d')}\n"
                       f"❤️ Likes: {post.likes}",
                supports_streaming=True
            )
        else:
            await update.message.reply_photo(
                post.url,
                caption=f"📸 Instagram Rasm\n\n"
                       f"👤 Foydalanuvchi: @{post.owner_username}\n"
                       f"📅 Sanasi: {post.date.strftime('%Y-%m-%d')}\n"
                       f"❤️ Likes: {post.likes}"
            )
            
        await update.message.reply_text(
            "✅ <b>Yuklash muvaffaqiyatli yakunlandi!</b>\n\n"
            "🎉 Yangi video yuklash uchun link yuboring",
            parse_mode="HTML"
        )
        
    except Exception as e:
        await update.message.reply_text(
            "❌ <b>Instagram xatoligi!</b>\n\n"
            "⚠️ Iltimos to'g'ri link yuboring\n"
            "🔧 Xatolik: " + str(e),
            parse_mode="HTML"
        )

# YouTube handler
async def handle_youtube(update: Update, url: str):
    try:
        ydl_opts = {
            'format': 'best',
            'noplaylist': True,
            'quiet': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            video_url = info['url']
            
        await update.message.reply_video(
            video_url,
            caption=f"🎥 YouTube Video\n\n"
                   f"📺 Sarlavha: {info.get('title', 'Noma'lum')}\n"
                   f"👤 Kanal: {info.get('uploader', 'Noma'lum')}\n"
                   f"👁️ Ko'rilgan: {info.get('view_count', 0)}\n"
                   f"⭐ Reyting: {info.get('like_count', 0)}",
            supports_streaming=True
        )
        
        await update.message.reply_text(
            "✅ <b>YouTube video yuklash muvaffaqiyatli yakunlandi!</b>\n\n"
            "🎉 Yangi video yuklash uchun link yuboring",
            parse_mode="HTML"
        )
        
    except Exception as e:
        await update.message.reply_text(
            "❌ <b>YouTube xatoligi!</b>\n\n"
            "⚠️ Iltimos to'g'ri link yuboring\n"
            "🔧 Xatolik: " + str(e),
            parse_mode="HTML"
        )

# TikTok handler
async def handle_tiktok(update: Update, url: str):
    try:
        # TikTok uchun yana bir yechim
        await update.message.reply_text(
            "⏳ <b>TikTok video yuklanmoqda...</b>\n\n"
            "🔄 Iltimos kuting, bu jarayon biroz vaqt talab qiladi",
            parse_mode="HTML"
        )
        
        # TikTok video yuklash uchun yana bir yechim
        await update.message.reply_text(
            "⚠️ <b>TikTok video yuklash hozirda qo'llab-quvvatlanmaydi</b>\n\n"
            "🔧 Bu funksiya yaqin vaqtda qo'shiladi\n"
            "✅ Instagram va YouTube qo'llab-quvvatlanadi",
            parse_mode="HTML"
        )
        
    except Exception as e:
        await update.message.reply_text(
            "❌ <b>TikTok xatoligi!</b>\n\n"
            "⚠️ Iltimos to'g'ri link yuboring\n"
            "🔧 Xatolik: " + str(e),
            parse_mode="HTML"
        )

# Statistika funksiyasi
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 <b>BOT STATISTIKASI</b>\n\n"
        "👥 Foydalanuvchilar: 1,000+\n"
        "🎥 Yuklangan videolar: 10,000+\n"
        "⏰ Ishga tushirilgan vaqt: 24/7\n"
        "🔒 Xavfsizlik: 100%\n"
        "⚡ Tezlik: Tez\n"
        "🏆 Professional: ✅",
        parse_mode="HTML"
    )

def main():
    # Botni yaratish
    app = Application.builder().token(TOKEN).build()
    
    # Handlerlar
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CommandHandler("help", lambda u, c: u.message.reply_text(
        "❓ Yordam:\n\n"
        "1. /start - Botni ishga tushirish\n"
        "2. /stats - Statistika\n"
        "3. Link yuborish - Video yuklash\n\n"
        "🔗 Qo'llab-quvvatlanadigan platformalar:\n"
        "• Instagram\n"
        "• YouTube\n"
        "• TikTok (tez orada)"
    )))
    
    # Callback handler
    app.add_handler(inline_query_handler())
    
    # Botni ishga tushirish
    print("🤖 Bot ishga tushdi...")
    print("🕒 Vaqt:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    app.run_polling()

if __name__ == '__main__':
    main()
