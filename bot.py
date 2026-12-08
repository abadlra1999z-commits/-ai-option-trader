import os
import logging
import threading
import json
import urllib.request
import urllib.parse

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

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


def get_market_data(symbol):
    api_key = os.environ.get("TWELVE_API_KEY")

    if not api_key:
        raise ValueError("مفتاح Twelve Data غير مضبوط")

    params = urllib.parse.urlencode({
        "symbol": symbol,
        "interval": "1min",
        "outputsize": 6,
        "apikey": api_key,
    })

    url = "https://api.twelvedata.com/time_series?" + params

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "AI-Option-Trader"}
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode("utf-8"))

    if "values" not in data:
        raise ValueError(data.get("message", "تعذر جلب بيانات السوق"))

    if len(data["values"]) < 6:
        raise ValueError("بيانات السوق غير كافية للتحليل")

    return data["values"]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في بوت AI Option Trader 🤖\n\n"
        "📊 /analyze EUR/USD - تحليل زوج العملات\n"
        "💱 /pairs - عرض الأزواج\n"
        "⏱ /timeframe - مدة التحليل\n"
        "❓ /help - المساعدة\n\n"
        "مدة التحليل: 5 دقائق"
    )


async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "اكتب زوج العملات بعد الأمر.\n"
            "مثال: /analyze EUR/USD"
        )
        return

    symbol = context.args[0].upper()

    await update.message.reply_text(
        f"⏳ جارٍ تحليل {symbol} لمدة 5 دقائق..."
    )

    try:
        values = get_market_data(symbol)
        closes = [float(item["close"]) for item in values]

        latest = closes[0]
        oldest = closes[5]

        bullish = 0
        bearish = 0

        for i in range(5):
            if closes[i] > closes[i + 1]:
                bullish += 1
            elif closes[i] < closes[i + 1]:
                bearish += 1

        if latest > oldest and bullish >= 3:
            signal = "🟢 CALL"
            strength = "متوسطة إلى قوية" if bullish >= 4 else "متوسطة"
            trend = "صاعد"
        elif latest < oldest and bearish >= 3:
            signal = "🔴 PUT"
            strength = "متوسطة إلى قوية" if bearish >= 4 else "متوسطة"
            trend = "هابط"
        else:
            signal = "🟡 انتظار"
            strength = "ضعيفة أو غير واضحة"
            trend = "متذبذب"

        result = (
            f"📊 تحليل {symbol}\n\n"
            f"💰 آخر سعر: {latest}\n"
            f"📈 الاتجاه: {trend}\n"
            f"🟢 شموع صاعدة: {bullish}\n"
            f"🔴 شموع هابطة: {bearish}\n\n"
            f"🎯 الإشارة: {signal}\n"
            f"💪 قوة الإشارة: {strength}\n"
            f"⏱ مدة التحليل: 5 دقائق\n\n"
            "⚠️ الإشارة تقديرية وليست ضمانًا للربح. "
            "التحليل يعتمد على آخر 5 دقائق من البيانات."
        )

        await update.message.reply_text(result)

    except Exception as error:
        logger.exception("Analysis error")
        await update.message.reply_text(
            f"❌ تعذر التحليل:\n{str(error)}"
        )


async def pairs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "الأزواج المتاحة للتجربة:\n\n"
        "EUR/USD\n"
        "GBP/USD\n"
        "USD/JPY\n"
        "AUD/USD\n"
        "USD/CAD"
    )


async def timeframe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⏱ مدة التحليل: 5 دقائق\n"
        "يعتمد التحليل على آخر 5 شموع، "
        "كل شمعة مدتها دقيقة واحدة."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "استخدم الأمر:\n"
        "/analyze EUR/USD\n\n"
        "لتحليل زوج العملات لمدة 5 دقائق."
    )


async def post_init(app):
    bot = await app.bot.get_me()
    logger.info("Connected to Telegram: @%s", bot.username)


def main():
    token = os.environ.get("BOT_TOKEN", "").strip()

    if not token:
        raise RuntimeError("BOT_TOKEN غير مضبوط")

    port = int(os.environ.get("PORT", "10000"))

    server = ThreadingHTTPServer(
        ("0.0.0.0", port),
        HealthHandler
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

    logger.info("Starting bot...")
    app.run_polling()


if __name__ == "__main__":
    main()
