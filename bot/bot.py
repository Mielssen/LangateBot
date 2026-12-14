import os

from dotenv import load_dotenv
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters
)

from bot.handlers.start import start_command, help_command
from bot.handlers.registration import registration_handler
from bot.handlers.account import account_handler
from bot.handlers.profile import profile_handler
from bot.handlers.services import (
    balance_handler,
    payments_handler,
    requests_handler,
    support_handler
)

load_dotenv()


def run_bot():
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError("BOT_TOKEN не знайдено у файлі .env")

    application = ApplicationBuilder().token(token).build()

    application.add_handler(registration_handler)
    application.add_handler(account_handler)
    application.add_handler(support_handler)

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))

    application.add_handler(profile_handler)
    application.add_handler(balance_handler)
    application.add_handler(payments_handler)
    application.add_handler(requests_handler)

    application.add_handler(
        MessageHandler(
            filters.Regex("^ℹ️ Допомога$"),
            help_command
        )
    )

    print("Langate Telegram Bot запущено!")

    application.run_polling()


if __name__ == "__main__":
    run_bot()