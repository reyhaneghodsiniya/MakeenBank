from telegram import KeyboardButton, ReplyKeyboardMarkup

from main.robot import messages


def admin_menu():
    keyboard = [
        [KeyboardButton(messages.BUTTON_USERS)],
        [KeyboardButton(messages.BUTTON_ALL_TRANSACTIONS), KeyboardButton(messages.BUTTON_RECENT_TRANSACTIONS)],
        [KeyboardButton(messages.BUTTON_SEARCH_TRANSACTION)],
        [KeyboardButton(messages.BUTTON_ACTIVATE), KeyboardButton(messages.BUTTON_DEACTIVATE)],
        [KeyboardButton(messages.BUTTON_SWITCH_USER)],
        [KeyboardButton(messages.BUTTON_LOGOUT)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
