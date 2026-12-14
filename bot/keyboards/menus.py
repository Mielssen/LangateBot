from telegram import ReplyKeyboardMarkup, KeyboardButton

def main_menu():
    keyboard = [
        [KeyboardButton("📝 Реєстрація абонента")],
        [KeyboardButton("🔗 Прив'язати особовий рахунок")],
        [KeyboardButton("👤 Мій профіль")],
        [KeyboardButton("ℹ️ Допомога")]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        is_persistent=True
    )


def cancel_menu():
    return ReplyKeyboardMarkup(
        [[KeyboardButton("❌ Скасувати")]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
