from telegram import ReplyKeyboardMarkup, KeyboardButton


def main_menu():
    keyboard = [
        [
            KeyboardButton("👤 Мій профіль"),
            KeyboardButton("💳 Мій баланс")
        ],
        [
            KeyboardButton("📄 Історія платежів"),
            KeyboardButton("📝 Мої заявки")
        ],
        [
            KeyboardButton("🔗 Прив'язати особовий рахунок")
        ],
        [
            KeyboardButton("📝 Реєстрація абонента"),
            KeyboardButton("🛠 Підтримка")
        ],
        [
            KeyboardButton("ℹ️ Допомога")
        ]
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