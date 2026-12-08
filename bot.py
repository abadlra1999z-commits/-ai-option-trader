import os
import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"AI Option Trader is running")
    def log_message(self, *args):
        pass
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في بوت AI Option Trader 🤖\n\n"
        "/analyze - تحليل زوج عملات\n"
        "/pairs - عرض الأزواج\n"
        "/timeframe - مدة الصفقة\n"
        "/help - المساعدة"
    )
async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 اكتب زوج العملات، مثال: EUR/USD\n"
        "بيانات السوق الحية غير مربوطة حتى الآن."
    )
async def pairs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "EUR/USD\nGBP/USD\nUSD/JPY\nAUD/USD"
    )
async def timeframe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "اختر مدة التحليل: دقيقة واحدة أو 5 دقائق."
    )
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "استخدم /analyze لبدء التحليل."
    )
async def post_init(app):
    bot = await app.bot.get_me()
    logger.info("تم الاتصال بتليجرام بنجاح: @%s", bot.username)
def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN غير مضبوط في Render")
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(
        ("0.0.0.0", port), HealthHandler
    )
    threading.Thread(
        target=server.serve_forever,
        daemon=True
    ).start()
    app = (
        ApplicationBuilder()
        .token(token)
        .post_init(post_init)
        .build()
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("analyze", analyze))
    app.add_handler(CommandHandler("pairs", pairs))
    app.add_handler(CommandHandler("timeframe", timeframe))
    app.add_handler(CommandHandler("help", help_command))
    logger.info("بدء تشغيل البوت...")
    app.run_polling()
if __name__ == "__main__":
    main()
