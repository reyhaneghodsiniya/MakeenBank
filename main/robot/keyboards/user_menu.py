from telegram import ReplyKeyboardMarkup, KeyboardButton


def user_menu():
    keyboard = [
        [KeyboardButton("مشاهده موجودی")],
        [KeyboardButton("انتقال وجه")],
        [KeyboardButton("تاریخچه تراکنش‌ها")],
        [KeyboardButton("خروج از حساب")]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )
    