import os
from datetime import datetime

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

API_URL = (
    f"http://{os.getenv('API_HOST', '127.0.0.1')}:"
    f"{os.getenv('API_PORT', '8000')}"
)

SUPPORT_MESSAGE = 0


def status_label(status):
    statuses = {
        "active": "Активний",
        "blocked": "Заблокований",
        "pending": "Очікує опрацювання",
        "completed": "Виконано",
        "cancelled": "Скасовано",
        "rejected": "Відхилено"
    }

    return statuses.get(status, status)


def request_type_label(request_type):
    types = {
        "connection": "Підключення",
        "registration": "Реєстрація",
        "support": "Підтримка"
    }

    return types.get(request_type, request_type)


async def show_balance(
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
                "💳 Інформація про ваш рахунок\n\n"
                f"Особовий рахунок: {data['account_number']}\n"
                f"Баланс: {data['balance']:.2f} грн\n"
                f"Статус: {status_label(data['status'])}\n\n"
                f"Тариф: {data['tariff_name']}\n"
                f"Швидкість: {data['speed_mbps']} Мбіт/с",
                reply_markup=main_menu()
            )

        elif response.status_code == 404:
            await update.message.reply_text(
                "Ваш Telegram ще не прив'язаний до особового рахунку.",
                reply_markup=main_menu()
            )

        else:
            await update.message.reply_text(
                "Не вдалося отримати інформацію про баланс.",
                reply_markup=main_menu()
            )

    except httpx.RequestError:
        await update.message.reply_text(
            "Сервер API наразі недоступний.",
            reply_markup=main_menu()
        )


async def show_payments(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    telegram_user_id = update.effective_user.id

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                f"{API_URL}/api/accounts/telegram/{telegram_user_id}/payments"
            )

        if response.status_code == 404:
            await update.message.reply_text(
                "Ваш Telegram ще не прив'язаний до особового рахунку.",
                reply_markup=main_menu()
            )
            return

        if response.status_code != 200:
            await update.message.reply_text(
                "Не вдалося отримати історію платежів.",
                reply_markup=main_menu()
            )
            return

        payments = response.json()

        if not payments:
            await update.message.reply_text(
                "📄 У вас поки немає платежів.",
                reply_markup=main_menu()
            )
            return

        text = "📄 Історія платежів\n\n"

        for payment in payments:
            payment_date = datetime.fromisoformat(
                payment["payment_date"]
            ).strftime("%d.%m.%Y %H:%M")

            text += (
                f"Платіж №{payment['id']}\n"
                f"Дата: {payment_date}\n"
                f"Сума: {payment['amount']:.2f} грн\n"
                f"Статус: {status_label(payment['status'])}\n"
                f"Опис: {payment['description'] or 'Не вказано'}\n\n"
            )

        await update.message.reply_text(
            text,
            reply_markup=main_menu()
        )

    except httpx.RequestError:
        await update.message.reply_text(
            "Сервер API наразі недоступний.",
            reply_markup=main_menu()
        )


async def show_requests(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    telegram_user_id = update.effective_user.id

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                f"{API_URL}/api/requests/telegram/{telegram_user_id}"
            )

        if response.status_code != 200:
            await update.message.reply_text(
                "Не вдалося отримати список заявок.",
                reply_markup=main_menu()
            )
            return

        requests = response.json()

        if not requests:
            await update.message.reply_text(
                "📝 У вас поки немає заявок.",
                reply_markup=main_menu()
            )
            return

        text = "📝 Ваші заявки\n\n"

        for request in requests:
            created_at = datetime.fromisoformat(
                request["created_at"]
            ).strftime("%d.%m.%Y %H:%M")

            text += (
                f"Заявка №{request['id']}\n"
                f"Тип: {request_type_label(request['request_type'])}\n"
                f"Статус: {status_label(request['status'])}\n"
                f"Дата: {created_at}\n"
            )

            details = request.get("details") or {}

            message = details.get("message")

            if message:
                text += f"Звернення: {message}\n"

            if request.get("comment"):
                text += f"Коментар: {request['comment']}\n"

            text += "\n"

        await update.message.reply_text(
            text,
            reply_markup=main_menu()
        )

    except httpx.RequestError:
        await update.message.reply_text(
            "Сервер API наразі недоступний.",
            reply_markup=main_menu()
        )


async def start_support(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data.pop("support_message", None)

    await update.message.reply_text(
        "🛠 Звернення до підтримки\n\n"
        "Опишіть вашу проблему або запитання.\n\n"
        "Ваше звернення буде збережено в системі "
        "та передано на опрацювання.",
        reply_markup=cancel_menu()
    )

    return SUPPORT_MESSAGE


async def send_support_request(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.message.text.strip()

    if len(message) < 5:
        await update.message.reply_text(
            "Звернення має містити щонайменше 5 символів. "
            "Опишіть проблему детальніше."
        )
        return SUPPORT_MESSAGE

    if len(message) > 2000:
        await update.message.reply_text(
            "Звернення не повинно перевищувати 2000 символів."
        )
        return SUPPORT_MESSAGE

    telegram_user_id = update.effective_user.id

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"{API_URL}/api/requests/telegram/{telegram_user_id}",
                json={
                    "message": message
                }
            )

        if response.status_code == 201:
            data = response.json()

            await update.message.reply_text(
                "✅ Звернення успішно створено!\n\n"
                f"Номер звернення: {data['id']}\n"
                "Статус: Очікує опрацювання.\n\n"
                "Ви можете переглянути його у розділі «Мої заявки».",
                reply_markup=main_menu()
            )

        elif response.status_code == 403:
            await update.message.reply_text(
                "Спочатку необхідно прив'язати особовий рахунок.",
                reply_markup=main_menu()
            )

        else:
            await update.message.reply_text(
                "Не вдалося створити звернення. Спробуйте пізніше.",
                reply_markup=main_menu()
            )

    except httpx.RequestError:
        await update.message.reply_text(
            "Сервер API наразі недоступний.",
            reply_markup=main_menu()
        )

    context.user_data.pop("support_message", None)

    return ConversationHandler.END


async def cancel_support(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data.pop("support_message", None)

    await update.message.reply_text(
        "Створення звернення скасовано.",
        reply_markup=main_menu()
    )

    return ConversationHandler.END


balance_handler = MessageHandler(
    filters.Regex("^💳 Мій баланс$"),
    show_balance
)

payments_handler = MessageHandler(
    filters.Regex("^📄 Історія платежів$"),
    show_payments
)

requests_handler = MessageHandler(
    filters.Regex("^📝 Мої заявки$"),
    show_requests
)

support_handler = ConversationHandler(
    entry_points=[
        MessageHandler(
            filters.Regex("^🛠 Підтримка$"),
            start_support
        )
    ],
    states={
        SUPPORT_MESSAGE: [
            MessageHandler(
                filters.TEXT
                & ~filters.COMMAND
                & ~filters.Regex("^❌ Скасувати$"),
                send_support_request
            )
        ]
    },
    fallbacks=[
        CommandHandler("cancel", cancel_support),
        MessageHandler(
            filters.Regex("^❌ Скасувати$"),
            cancel_support
        )
    ],
    allow_reentry=True
)