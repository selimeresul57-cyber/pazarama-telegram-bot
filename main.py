
import os
import logging
from collections import Counter
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["BOT_TOKEN"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Pazarama Checker hazır!\n\n"
        "TXT dosyanı gönder, kayıtları sayayım."
    )

async def txt_kontrol(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document

    if not document.file_name.lower().endswith(".txt"):
        await update.message.reply_text("Lütfen TXT dosyası gönder.")
        return

    if document.file_size > 2_000_000:
        await update.message.reply_text("Dosya çok büyük.")
        return

    file = await document.get_file()
    data = await file.download_as_bytearray()

    try:
        content = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        await update.message.reply_text("Dosya UTF-8 formatında olmalı.")
        return

    lines = [x.strip() for x in content.splitlines() if x.strip()]
    unique = list(dict.fromkeys(lines))
    duplicates = len(lines) - len(unique)

    report = (
        "📊 PAZARAMA RAPORU\n\n"
        f"📁 Toplam satır: {len(lines)}\n"
        f"📌 Benzersiz kayıt: {len(unique)}\n"
        f"🔁 Tekrar eden: {duplicates}\n\n"
        "🟡 Hesap durumu: API bağlantısı bekleniyor."
    )

    await update.message.reply_text(report)

async def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, txt_kontrol))
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await app.updater.stop()
    await app.stop()
    await app.shutdown()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
