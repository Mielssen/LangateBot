import os
import httpx

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters

from bot.keyboards.menus import main_menu

load_dotenv()

API_URL = f"http://{os.getenv('API_HOST', '127.0.0.1')}:{os.getenv('API_PORT', '8000')}"


async def show_profile(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    telegram_user_id = update.effective_user.id

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                f"{API_URL}/api/accounts/telegram/{telegram_user_id}"
            )

        if response.status_code == 200:
            data = response.json()


            await update.message.reply_text(
                "👤 Ваш профіль абонента\n\n"
                f"ПІБ: {data['full_name']}\n"
                f"Телефон: {data['phone']}\n"
                f"Адреса: {data['address']}\n\n"
                f"Особовий рахунок: {data['account_number']}\n"
                f"Баланс: {data['balance']:.2f} грн\n"
                f"Статус рахунку: {data['status']}\n\n"
                f"Тариф: {data['tariff_name']}\n"
                f"Швидкість: {data['speed_mbps']} Мбіт/с",
                reply_markup=main_menu()
            )


        elif response.status_code == 404:
            await update.message.reply_text(
                "ℹ️ Ваш Telegram ще не прив'язаний до особового рахунку.\n\n"
                "Скористайтеся кнопкою прив'язки рахунку.",
                reply_markup=main_menu()
            )

        else:
            await update.message.reply_text(
                "❌ Не вдалося отримати інформацію про профіль.",
                reply_markup=main_menu()
            )

    except httpx.RequestError:
        await update.message.reply_text(
            "❌ Сервер API наразі недоступний.",
            reply_markup=main_menu()
        )


profile_handler = MessageHandler(
    filters.Regex("^👤 Мій профіль$"),
    show_profile
)
