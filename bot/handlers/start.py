from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards.menus import main_menu


async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "Вітаємо у Langate Support! 👋\n\n"
        "Це демонстраційний сервіс для абонентів.\n\n"
        "За допомогою бота ви можете:\n"
        "• Зареєструватися в системі;\n"
        "• Прив'язати особовий рахунок;\n"
        "• Переглянути інформацію про свій профіль.\n\n"
        "Оберіть потрібну дію:",
        reply_markup=main_menu()
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "Довідка Langate Support\n\n"
        "📝 Реєстрація — створення нового абонента.\n"
        "🔗 Прив'язка — підключення Telegram до особового рахунку.\n"
        "👤 Профіль — перегляд інформації про абонента.\n\n"
        "Для початку роботи скористайтеся кнопками меню."
    )
