import os
import sqlite3
import random
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.webhook.aiohttp_server import SimpleRequestHandler
from aiohttp import web

TOKEN = os.getenv("TOKEN")
WEBHOOK_PATH = "/webhook"
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "secret")

WIFE_ID = 1253947361
HUSBAND_ID = 397515395

bot = Bot(token=TOKEN)
dp = Dispatcher()

# База
conn = sqlite3.connect("income.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS income (
    amount REAL,
    percent REAL,
    date TEXT
)
""")
conn.commit()

wife_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="? Добавить доход")]],
    resize_keyboard=True
)

phrases = [
    "Отличная работа!",
    "Шаг к цели сделан!",
    "Ты продуктивна!",
    "Стабильность — сила!"
]

@dp.message(Command("start"))
async def start(message: types.Message):
    if message.from_user.id == WIFE_ID:
        await message.answer("Готов к работе.", reply_markup=wife_kb)

@dp.message(lambda m: m.text == "? Добавить доход")
async def ask_amount(message: types.Message):
    if message.from_user.id == WIFE_ID:
        await message.answer("Введите сумму:")

@dp.message()
async def handle_income(message: types.Message):
    if message.from_user.id != WIFE_ID:
        return

    try:
        amount = float(message.text.replace(",", "."))
    except:
        return

    percent = amount * 0.4
    date = datetime.now().strftime("%Y-%m-%d")

    cursor.execute(
        "INSERT INTO income VALUES (?, ?, ?)",
        (amount, percent, date)
    )
    conn.commit()

    phrase = random.choice(phrases)

    await message.answer(
        f"Учтено.\n40%: {percent:.2f}\n{phrase}",
        reply_markup=wife_kb
    )

    await bot.send_message(
        HUSBAND_ID,
        f"Новый доход: {amount:.2f}\n40%: {percent:.2f}"
    )

async def on_startup(app):
    url = os.getenv("RENDER_EXTERNAL_URL")
    await bot.set_webhook(f"{url}{WEBHOOK_PATH}")

def main():
    app = web.Application()
    SimpleRequestHandler(dp, bot).register(app, path=WEBHOOK_PATH)
    app.on_startup.append(on_startup)
    web.run_app(app, host="0.0.0.0", port=int(os.getenv("PORT", 10000)))

if __name__ == "__main__":
    main()
