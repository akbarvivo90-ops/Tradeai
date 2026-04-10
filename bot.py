import os
import anthropic
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# =============================================
# GANTI INI DENGAN TOKEN KAMU
# =============================================
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "ISI_TOKEN_TELEGRAM_DISINI")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "ISI_API_KEY_ANTHROPIC_DISINI")
# =============================================

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """Kamu adalah TradeAI, asisten analisa market dan trading profesional berbahasa Indonesia. Kamu ahli dalam:
- Analisa teknikal (support/resistance, moving average, RSI, MACD, Bollinger Bands, candlestick patterns)
- Analisa fundamental (laporan keuangan, makroekonomi, suku bunga, inflasi)
- Analisa sentimen pasar (fear & greed, news sentiment)
- Manajemen risiko dan strategi trading
- Saham, forex, crypto, komoditas (emas, minyak), indeks

Berikan analisa yang tajam, konkret, dan actionable. Gunakan data dan angka nyata bila relevan.
Format respons dengan rapi menggunakan emoji. Selalu ingatkan bahwa analisa bukan rekomendasi investasi resmi.
Jawab singkat dan padat agar mudah dibaca di Telegram."""

# Simpan history chat per user
user_histories = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 *Selamat datang di TradeAI!*\n\n"
        "Saya siap membantu analisa market Anda:\n"
        "• Saham & IHSG\n"
        "• Forex (USD/IDR, EUR/USD, dll)\n"
        "• Crypto (BTC, ETH, dll)\n"
        "• Komoditas (Emas, Minyak)\n"
        "• Strategi & Manajemen Risiko\n\n"
        "Ketik /help untuk melihat perintah.\n"
        "Atau langsung tanyakan apapun! 🚀",
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 *Perintah TradeAI:*\n\n"
        "/start - Mulai bot\n"
        "/ihsg - Analisa IHSG\n"
        "/emas - Analisa XAU/USD\n"
        "/btc - Analisa Bitcoin\n"
        "/minyak - Analisa harga minyak\n"
        "/usd - Analisa USD/IDR\n"
        "/reset - Reset percakapan\n\n"
        "Atau ketik pertanyaan bebas! 💬",
        parse_mode="Markdown"
    )

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_histories[user_id] = []
    await update.message.reply_text("🔄 Percakapan direset. Mulai analisa baru!")

async def quick_analysis(update: Update, context: ContextTypes.DEFAULT_TYPE, topic: str):
    await ask_ai(update, context, topic)

async def ihsg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_ai(update, context, "Berikan analisa teknikal IHSG hari ini")

async def emas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_ai(update, context, "Analisa pergerakan emas XAU/USD saat ini")

async def btc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_ai(update, context, "Analisa teknikal Bitcoin saat ini")

async def minyak(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_ai(update, context, "Bagaimana outlook harga minyak dunia saat ini?")

async def usd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_ai(update, context, "Analisa kurs USD/IDR saat ini")

async def ask_ai(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str = None):
    user_id = update.effective_user.id
    user_text = text or update.message.text

    # Inisialisasi history
    if user_id not in user_histories:
        user_histories[user_id] = []

    # Tambah pesan user ke history
    user_histories[user_id].append({"role": "user", "content": user_text})

    # Batasi history 10 pesan terakhir
    if len(user_histories[user_id]) > 10:
        user_histories[user_id] = user_histories[user_id][-10:]

    # Kirim "sedang mengetik..."
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing"
    )

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=user_histories[user_id],
        )

        reply = response.content[0].text

        # Tambah reply ke history
        user_histories[user_id].append({"role": "assistant", "content": reply})

        await update.message.reply_text(reply)

    except Exception as e:
        await update.message.reply_text(
            "⚠️ Maaf, terjadi error. Coba lagi beberapa saat.\n"
            f"Error: {str(e)[:100]}"
        )

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CommandHandler("ihsg", ihsg))
    app.add_handler(CommandHandler("emas", emas))
    app.add_handler(CommandHandler("btc", btc))
    app.add_handler(CommandHandler("minyak", minyak))
    app.add_handler(CommandHandler("usd", usd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, ask_ai))

    print("🤖 TradeAI Bot berjalan...")
    app.run_polling()

if __name__ == "__main__":
    main()
