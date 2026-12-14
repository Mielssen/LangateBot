
import os
import re
import httpx

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    CommandHandler,
    filters
)

from bot.keyboards.menus import main_menu, cancel_menu

load_dotenv()

API_URL = f"http://{os.getenv('API_HOST', '127.0.0.1')}:{os.getenv('API_PORT', '8000')}"

ACCOUNT_NUMBER, ACCOUNT_PHONE = range(2)


def validate_account_number(value):
    value = value.strip()
    return bool(re.fullmatch(r"\d{6,30}", value))


def validate_phone(value):
    return bool(re.fullmatch(r"\+380\d{9}", value.strip()))


async def start_link(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data.pop("link_account_number", None)

    await update.message.reply_text(
        "🔗 Прив'язка особового рахунку\n\n"
        "Введіть номер вашого особового рахунку:",
        reply_markup=cancel_menu()
    )

    return ACCOUNT_NUMBER


async def get_account_number(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    account_number = update.message.text.strip()

    if not validate_account_number(account_number):
        await update.message.reply_text(
            "❌ Некоректний номер особового рахунку.\n\n"
            "Номер повинен містити від 6 до 30 цифр.\n"
            "Спробуйте ще раз."
        )
        return ACCOUNT_NUMBER

    context.user_data["link_account_number"] = account_number

    await update.message.reply_text(
        "✅ Номер рахунку прийнято.\n\n"
        "Тепер введіть номер телефону, "
        "який зареєстрований у вашому особовому рахунку:\n\n"
        "Формат: +380XXXXXXXXX\n"
        "Наприклад: +380501234567"
    )

    return ACCOUNT_PHONE


async def get_account_phone(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    phone = update.message.text.strip()

    if not validate_phone(phone):
        await update.message.reply_text(
            "❌ Некоректний номер телефону.\n\n"
            "Введіть номер у форматі +380XXXXXXXXX.\n"
            "Наприклад: +380501234567"
        )
        return ACCOUNT_PHONE

    payload = {
        "account_number": context.user_data["link_account_number"],
        "phone": phone,
        "telegram_user_id": update.effective_user.id
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"{API_URL}/api/accounts/link",
                json=payload
            )

        if response.status_code == 200:
            await update.message.reply_text(
                "✅ Особовий рахунок успішно прив'язано!\n\n"
                f"Номер рахунку: {payload['account_number']}\n"
                "Тепер ви можете переглядати інформацію "
                "про свій профіль через Telegram.",
                reply_markup=main_menu()
            )

        else:
            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = None

            if isinstance(detail, str):
                error = detail
            elif response.status_code == 404:
                error = (
                    "Особовий рахунок не знайдено або "
                    "вказаний номер телефону не відповідає рахунку."
                )
            elif response.status_code == 409:
                error = (
                    "Цей Telegram або особовий рахунок "
                    "вже прив'язаний до іншого облікового запису."
                )
            else:
                error = (
                    "Перевірте правильність введених даних "
                    "або спробуйте пізніше."
                )

            await update.message.reply_text(
                "❌ Не вдалося прив'язати рахунок.\n\n"
                f"{error}",
                reply_markup=main_menu()
            )

    except httpx.RequestError:
        await update.message.reply_text(
            "❌ Не вдалося з'єднатися з сервером API.\n"
            "Переконайтеся, що Backend запущений.",
            reply_markup=main_menu()
        )

    context.user_data.pop("link_account_number", None)
    return ConversationHandler.END


async def cancel_link(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data.pop("link_account_number", None)

    await update.message.reply_text(
        "Прив'язку рахунку скасовано.",
        reply_markup=main_menu()
    )

    return ConversationHandler.END


account_handler = ConversationHandler(
    entry_points=[
        MessageHandler(
            filters.Regex("^🔗 Прив'язати особовий рахунок$"),
            start_link
        )
    ],
    states={
        ACCOUNT_NUMBER: [
            MessageHandler(
                filters.TEXT
                & ~filters.COMMAND
                & ~filters.Regex("^❌ Скасувати$"),
                get_account_number
            )
        ],
        ACCOUNT_PHONE: [
            MessageHandler(
                filters.TEXT
                & ~filters.COMMAND
                & ~filters.Regex("^❌ Скасувати$"),
                get_account_phone
            )
        ]
    },
    fallbacks=[
        CommandHandler("cancel", cancel_link),
        MessageHandler(
            filters.Regex("^❌ Скасувати$"),
            cancel_link
        )
    ],
    allow_reentry=True
)
