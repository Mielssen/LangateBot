from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards.menus import main_menu


async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "Вітаємо у Langate Support! 👋\n\n"
        "Це демонстраційний сервіс для абонентів "
        "ТОВ «Лангейт».\n\n"
        "За допомогою бота ви можете:\n"
        "• Зареєструвати заявку на підключення;\n"
        "• Прив'язати особовий рахунок;\n"
        "• Переглядати профіль і баланс;\n"
        "• Переглядати історію платежів;\n"
        "• Перевіряти свої заявки;\n"
        "• Звертатися до служби підтримки.\n\n"
        "Оберіть потрібну дію:",
        reply_markup=main_menu()
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "ℹ️ Довідка Langate Support\n\n"
        "📝 Реєстрація — заявка нового клієнта на підключення.\n"
        "🔗 Прив'язка — підключення Telegram до існуючого рахунку.\n"
        "👤 Профіль — інформація про абонента.\n"
        "💳 Баланс — поточний баланс особового рахунку.\n"
        "📄 Платежі — історія платежів.\n"
        "📝 Мої заявки — перегляд створених заявок.\n"
        "🛠 Підтримка — створення звернення до компанії.\n\n"
        "Для початку роботи скористайтеся кнопками меню."
    )