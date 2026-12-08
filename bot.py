import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"AI Option Trader is running")

    def log_message(self, *args):
        pass


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "اهلاً بك في بوت AI Option Trader 🤖\n\n"
        "اختر الأمر:\n"
        "/analyze - تحليل زوج عملات\n"
        "/pairs - عرض الأزواج\n"
        "/timeframe - مدة الصفقة\n"
        "/help - المساعدة\n\n"
        "ملاحظة: التحليل يحتاج إلى ربط مصدر بيانات السوق."
    )


async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 اكتب زوج العملات، مثال:\nEUR/USD\n\n"
        "تنبيه: لم يتم ربط بيانات السوق الحية بعد، "
        "لذلك لا أستطيع إعطاء إشارة UP أو DOWN موثوقة."
    )


async def pairs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "الأزواج المتاحة للاختيار:\nEUR/USD\nGBP/USD\nUSD/JPY\nAUD/USD"
    )


async def timeframe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "اختر مدة التحليل:\n1 دقيقة أو 5 دقائق."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "هذا البوت للتحليل فقط، ولا ينفذ صفقات.\n"
        "استخدم /analyze لبدء التحليل."
    )


def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN غير مضبوط في Render")

    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(
        ("0.0.0.0", port), HealthHandler
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()

    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("analyze", analyze))
    app.add_handler(CommandHandler("pairs", pairs))
    app.add_handler(CommandHandler("timeframe", timeframe))
    app.add_handler(CommandHandler("help", help_command))

    app.run_polling()


if __name__ == "__main__":
    main()
