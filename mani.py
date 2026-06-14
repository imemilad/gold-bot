import asyncio
import requests
from aiogram import Bot, Dispatcher

# 🔑 تنظیمات
BOT_TOKEN = "8199481539:AAEpN2iQSdmcpq_CIEjP1t6iqRXE9I3dt1s"
CHANNEL_ID = "@home_mika"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# 📡 گرفتن قیمت طلا
def get_gold_price():
    url = "https://api.gold-api.com/price/XAU"

    try:
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            print("❌ مشکل در دریافت دیتا")
            return None

        data = response.json()

        price = data["price"]   # ✅ این درسته

        return price

    except Exception as e:
        print("❌ ارور:", e)
        return None

    except Exception as e:
        print("❌ ارور:", e)
        return None


# 📤 ارسال به کانال
async def send_price():
    last_price = None  # برای جلوگیری از اسپم

    while True:
        price = get_gold_price()

        if price:
            # فقط وقتی تغییر کرد بفرست (حرفه‌ای 😎)
            if price != last_price:
                text = f"💰 قیمت لحظه‌ای طلا (XAU/USD):\n\n{price} دلار"

                try:
                    await bot.send_message(CHANNEL_ID, text)
                    print("✅ ارسال شد:", price)

                    last_price = price

                except Exception as e:
                    print("❌ خطا در ارسال:", e)

        else:
            print("⚠️ قیمت دریافت نشد")

        await asyncio.sleep(60)  # هر 1 دقیقه


# ▶️ اجرای بات
async def main():
    asyncio.create_task(send_price())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())