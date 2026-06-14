import asyncio
import requests
from datetime import datetime
from aiogram import Bot

# 🔑 تنظیمات
BOT_TOKEN = "8199481539:AAEpN2iQSdmcpq_CIEjP1t6iqRXE9I3dt1s"
CHANNEL_ID = "@home_mika"

bot = Bot(token=BOT_TOKEN)


# 📡 گرفتن قیمت (چند API برای اطمینان)
def get_gold_price():
    urls = [
        "https://api.gold-api.com/price/XAU",
        "https://api.metals.live/v1/spot/gold"
    ]

    for url in urls:
        try:
            response = requests.get(
                url,
                timeout=5,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            if response.status_code != 200:
                continue

            data = response.json()

            # حالت 1 (gold-api)
            if isinstance(data, dict) and "price" in data:
                return float(data["price"])

            # حالت 2 (metals.live)
            if isinstance(data, list) and "gold" in data[0]:
                return float(data[0]["gold"])

        except:
            continue

    return None


# 📅 بررسی تعطیلی بازار (شنبه و یکشنبه)
def is_market_closed():
    day = datetime.utcnow().weekday()
    return day in [5, 6]  # 5=Saturday, 6=Sunday


# 📊 تشخیص کندل
def get_candle(prev_price, current_price):
    if prev_price is None:
        return "⚪️"

    if current_price > prev_price:
        return "🔵"  # صعودی
    elif current_price < prev_price:
        return "🔴"  # نزولی
    else:
        return "⚪️"


# 📤 ارسال پیام
async def send_price():
    last_price = None
    market_closed_sent = False  # جلوگیری از اسپم تعطیلی

    while True:
        try:
            # 🛑 اگر بازار تعطیل بود
            if is_market_closed():
                if not market_closed_sent:
                    await bot.send_message(
                        CHANNEL_ID,
                        "⛔️ بازار طلا تعطیل است (شنبه و یکشنبه)"
                    )
                    print("⛔️ بازار تعطیل")
                    market_closed_sent = True

                await asyncio.sleep(3600)  # هر 1 ساعت چک
                continue
            else:
                market_closed_sent = False

            price = get_gold_price()

            if price:
                candle = get_candle(last_price, price)

                # فقط اگر تغییر کرد
                if price != last_price:
                    text = f"""💰 قیمت لحظه‌ای طلا (XAU/USD)

{candle} {price} دلار
"""

                    await bot.send_message(CHANNEL_ID, text)
                    print("✅ ارسال شد:", price)

                    last_price = price
            else:
                print("⚠️ قیمت دریافت نشد")

        except Exception as e:
            print("❌ ارور:", e)

        await asyncio.sleep(60)  # هر 1 دقیقه


# ▶️ اجرای اصلی (بدون polling → بدون Conflict)
async def main():
    print("🚀 Bot Started...")
    await send_price()


if __name__ == "__main__":
    asyncio.run(main())