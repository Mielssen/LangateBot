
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

FULL_NAME, PHONE, EMAIL, ADDRESS, CONSENT = range(5)


def validate_full_name(value):
    value = " ".join(value.strip().split())

    pattern = r"^[А-Яа-яІіЇїЄєҐґA-Za-z]+(?:[-'’ʼ][А-Яа-яІіЇїЄєҐґA-Za-z]+)*(?:\s+[А-Яа-яІіЇїЄєҐґA-Za-z]+(?:[-'’ʼ][А-Яа-яІіЇїЄєҐґA-Za-z]+)*){1,2}$"

    return bool(re.fullmatch(pattern, value))


def validate_phone(value):
    return bool(re.fullmatch(r"\+380\d{9}", value.strip()))


def validate_email(value):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value.strip()))


def validate_address(value):
    value = value.strip()
    return len(value) >= 5 and len(value.split()) >= 1


async def start_registration(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data.clear()

    await update.message.reply_text(
        "📝 Реєстрація нового абонента\n\n"
        "Введіть ваше прізвище, ім'я та по батькові:",
        reply_markup=cancel_menu()
    )

    return FULL_NAME


async def get_full_name(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    full_name = " ".join(update.message.text.strip().split())

    if not validate_full_name(full_name):
        await update.message.reply_text(
            "❌ Некоректно введено ПІБ.\n\n"
            "Вкажіть прізвище та ім'я, а також по батькові за наявності.\n"
            "Використовуйте літери та дефіс.\n\n"
            "Наприклад: Іваненко Іван Іванович"
        )
        return FULL_NAME

    context.user_data["full_name"] = full_name

    await update.message.reply_text(
        "✅ ПІБ прийнято.\n\n"
        "Введіть номер телефону у форматі:\n"
        "+380XXXXXXXXX\n\n"
        "Наприклад: +380501234567"
    )

    return PHONE


async def get_phone(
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
        return PHONE

    context.user_data["phone"] = phone

    await update.message.reply_text(
        "✅ Номер телефону прийнято.\n\n"
        "Введіть електронну пошту.\n"
        "Якщо не бажаєте вказувати її, напишіть: -"
    )

    return EMAIL


async def get_email(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    email = update.message.text.strip()

    if email == "-":
        context.user_data["email"] = None
    elif not validate_email(email):
        await update.message.reply_text(
            "❌ Некоректна електронна пошта.\n\n"
            "Введіть адресу у форматі example@gmail.com "
            "або напишіть -, якщо не бажаєте її вказувати."
        )
        return EMAIL
    else:
        context.user_data["email"] = email

    await update.message.reply_text(
        "✅ Електронну пошту прийнято.\n\n"
        "Введіть адресу проживання:\n"
        "Наприклад: м. Чернівці, вул. Головна, 10"
    )

    return ADDRESS


async def get_address(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    address = " ".join(update.message.text.strip().split())

    if not validate_address(address):
        await update.message.reply_text(
            "❌ Адреса занадто коротка або некоректна.\n\n"
            "Введіть повну адресу проживання.\n"
            "Наприклад: м. Чернівці, вул. Головна, 10"
        )
        return ADDRESS

    context.user_data["address"] = address

    await update.message.reply_text(
        "✅ Адресу прийнято.\n\n"
        "Перед реєстрацією необхідно підтвердити згоду "
        "на обробку персональних даних.\n\n"
        "Ваші дані будуть передані до тестової системи Langate.\n\n"
        "Напишіть ТАК для підтвердження або НІ для відмови."
    )

    return CONSENT


async def get_consent(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    answer = update.message.text.strip().lower()

    if answer not in ["так", "ні"]:
        await update.message.reply_text(
            "Будь ласка, напишіть ТАК або НІ."
        )
        return CONSENT

    if answer == "ні":
        context.user_data.clear()

        await update.message.reply_text(
            "Реєстрацію скасовано. Ви не надали згоду "
            "на обробку персональних даних.",
            reply_markup=main_menu()
        )

        return ConversationHandler.END

    payload = {
        "full_name": context.user_data["full_name"],
        "phone": context.user_data["phone"],
        "email": context.user_data["email"],
        "address": context.user_data["address"],
        "consent_given": True
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"{API_URL}/api/subscribers",
                json=payload
            )

        if response.status_code == 201:
            subscriber = response.json()

            await update.message.reply_text(
                "✅ Реєстрацію успішно завершено!\n\n"
                f"Абонент: {subscriber['full_name']}\n"
                f"Телефон: {subscriber['phone']}\n"
                f"ID абонента: {subscriber['id']}\n\n"
                "Ваші дані збережено в тестовій системі.\n"
                "Для прив'язки Telegram скористайтеся "
                "відповідним пунктом меню.",
                reply_markup=main_menu()
            )

        else:
            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = None

            if isinstance(detail, str):
                error = detail
            elif response.status_code == 409:
                error = "Абонент із таким номером телефону вже зареєстрований."
            else:
                error = (
                    "Перевірте правильність введених даних "
                    "або спробуйте пізніше."
                )

            await update.message.reply_text(
                "❌ Не вдалося зареєструвати абонента.\n\n"
                f"{error}",
                reply_markup=main_menu()
            )

    except httpx.RequestError:
        await update.message.reply_text(
            "❌ Не вдалося з'єднатися з сервером API.\n"
            "Переконайтеся, що Backend запущений.",
            reply_markup=main_menu()
        )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel_registration(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data.clear()

    await update.message.reply_text(
        "Реєстрацію скасовано.",
        reply_markup=main_menu()
    )

    return ConversationHandler.END


registration_handler = ConversationHandler(
    entry_points=[
        MessageHandler(
            filters.Regex("^📝 Реєстрація абонента$"),
            start_registration
        )
    ],
    states={
        FULL_NAME: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Regex("^❌ Скасувати$"),
                get_full_name
            )
        ],
        PHONE: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Regex("^❌ Скасувати$"),
                get_phone
            )
        ],
        EMAIL: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Regex("^❌ Скасувати$"),
                get_email
            )
        ],
        ADDRESS: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Regex("^❌ Скасувати$"),
                get_address
            )
        ],
        CONSENT: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND & ~filters.Regex("^❌ Скасувати$"),
                get_consent
            )
        ]
    },
    fallbacks=[
        CommandHandler("cancel", cancel_registration),
        MessageHandler(
            filters.Regex("^❌ Скасувати$"),
            cancel_registration
        )
    ],
    allow_reentry=True
)
