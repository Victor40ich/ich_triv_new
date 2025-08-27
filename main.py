import asyncio
import requests
from telegram import Bot
from telegram.constants import ParseMode

    # 🔐 Токен бота
TOKEN = '7928801571:AAElQ_J6qieo6pvggLwinsZd4Q6YiFBpXOc'

    # 📢 Канал
CHANNEL_ID = '@ichnya'

    # 🌍 ID області (Чернігівська = 3)
REGION_ID = 143

bot = Bot(token=TOKEN)
previous_alert = None  # попередній стан

async def check_alerts():
    global previous_alert
    url = "https://alerts.com.ua/api/states"

    while True:
        try:
            response = requests.get(url)
            data = response.json()

            # знаходимо Чернігівську область
            chernihiv = next((s for s in data["states"] if s["name"] == "Чернігівська область"), None)
            if not chernihiv:
                print("[ERROR] Чернігівська область не знайдена в API")
                await asyncio.sleep(30)
                continue

            # шукаємо Прилуцький район у districts
            pryluky = next((d for d in chernihiv.get("districts", []) if d["id"] == REGION_ID), None)
            if not pryluky:
                print(f"[ERROR] Район з ID {REGION_ID} не знайдений")
                await asyncio.sleep(30)
                continue

            # поточний статус
            alert = pryluky["alert"]

            # перевірка зміни стану
            if alert != previous_alert:
                previous_alert = alert
                if alert:
                    text = "🚨 Повітряна тривога у Прилуцькому районі!"
                else:
                    text = "✅ Відбій у Прилуцькому районі!"
                await bot.send_message(CHAT_ID, text)
                print(f"[INFO] {text}")

        except Exception as e:
            print(f"[ERROR] {e}")

        await asyncio.sleep(30)  # перевірка кожні 30 секунд

async def main():
    await check_alerts()

if __name__ == "__main__":
    asyncio.run(main())