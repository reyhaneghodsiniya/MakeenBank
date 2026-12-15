from telegram import ReplyKeyboardMarkup, KeyboardButton

def register_menu():
    keyboard = [
        [KeyboardButton("ثبت نام")], [KeyboardButton("ورود")]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )