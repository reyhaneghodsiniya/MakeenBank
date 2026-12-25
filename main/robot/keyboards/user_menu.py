from telegram import KeyboardButton, ReplyKeyboardMarkup

from main.robot import messages


def user_menu(with_admin_switch=False):
    keyboard = [
        [KeyboardButton(messages.BUTTON_BALANCE),KeyboardButton(messages.BUTTON_PROFILE)],
        [KeyboardButton(messages.BUTTON_DEPOSIT), KeyboardButton(messages.BUTTON_WITHDRAW)],
        [KeyboardButton(messages.BUTTON_TRANSFER), KeyboardButton(messages.BUTTON_CHART)],
        [KeyboardButton(messages.BUTTON_HISTORY),KeyboardButton(messages.BUTTON_EXPENSE)],
    ]

    if with_admin_switch:
        keyboard.append([KeyboardButton(messages.BUTTON_SWITCH_ADMIN)])
    keyboard.append([KeyboardButton(messages.BUTTON_LOGOUT)])


    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

def withdraw_category_menu():
    """کیبورد انتخاب دسته‌بندی برداشت: هر دو دسته در یک ردیف."""
    titles = list(messages.WITHDRAW_CATEGORIES.values())
    keyboard = [[KeyboardButton(t) for t in titles[i:i + 2]] for i in range(0, len(titles), 2)]
    keyboard.append([KeyboardButton(messages.BUTTON_BACK)])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def withdraw_amount_menu():
    """کیبورد مرحله مبلغ برداشت: برگشت به انتخاب دسته‌بندی."""
    return ReplyKeyboardMarkup([[KeyboardButton(messages.BUTTON_BACK_PREVIOUS)]], resize_keyboard=True)

def expense_menu():
    """منوی دنگ. دکمه‌های دیگر آن در قدم‌های بعد اضافه می‌شوند."""
    keyboard = [
        [KeyboardButton(messages.BUTTON_EXPENSE_NEW), KeyboardButton(messages.BUTTON_EXPENSE_EDIT)],
        [KeyboardButton(messages.BUTTON_EXPENSE_MINE), KeyboardButton(messages.BUTTON_EXPENSE_DELETE)],
        [KeyboardButton(messages.BUTTON_EXPENSE_DEBTS),
        KeyboardButton(messages.BUTTON_EXPENSE_CREDITS)],
        [KeyboardButton(messages.BUTTON_BACK)],
        [KeyboardButton(messages.BUTTON_EXPENSE_PAY)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def expense_cancel_menu():
    """کیبورد مراحل ثبت دنگ که هنوز شرکت‌کننده‌ای اضافه نشده: فقط لغو."""
    return ReplyKeyboardMarkup([[KeyboardButton(messages.BUTTON_EXPENSE_CANCEL)]], resize_keyboard=True)

def expense_participants_menu():
    """کیبورد مرحله اضافه کردن شرکت‌کننده‌ها: پایان یا لغو."""
    keyboard = [
        [KeyboardButton(messages.BUTTON_EXPENSE_FINISH)],
        [KeyboardButton(messages.BUTTON_EXPENSE_CANCEL)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def expense_confirm_menu():
    """کیبورد تأیید نهایی دنگ."""
    keyboard = [
        [KeyboardButton(messages.BUTTON_EXPENSE_CONFIRM)],
        [KeyboardButton(messages.BUTTON_EXPENSE_CANCEL)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def expense_pay_cancel_menu():
    """کیبورد مرحله انتخاب دنگ برای پرداخت: فقط لغو."""
    return ReplyKeyboardMarkup([[KeyboardButton(messages.BUTTON_EXPENSE_PAY_CANCEL)]], resize_keyboard=True)

def expense_pay_confirm_menu():
    """کیبورد تأیید پرداخت سهم."""
    keyboard = [
        [KeyboardButton(messages.BUTTON_EXPENSE_PAY_CONFIRM)],
        [KeyboardButton(messages.BUTTON_EXPENSE_PAY_CANCEL)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def expense_delete_cancel_menu():
    return ReplyKeyboardMarkup([[KeyboardButton(messages.BUTTON_EXPENSE_DELETE_CANCEL)]], resize_keyboard=True)

def expense_delete_confirm_menu():
    keyboard = [
        [KeyboardButton(messages.BUTTON_EXPENSE_DELETE_CONFIRM)],
        [KeyboardButton(messages.BUTTON_EXPENSE_DELETE_CANCEL)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def _keyboard(*rows):
    return ReplyKeyboardMarkup([[KeyboardButton(title) for title in row] for row in rows], resize_keyboard=True)

def expense_edit_cancel_menu():
    return _keyboard([messages.BUTTON_EXPENSE_EDIT_CANCEL])

def expense_edit_total_menu():
    return _keyboard(
        [messages.BUTTON_EXPENSE_EDIT_YES],
        [messages.BUTTON_EXPENSE_EDIT_NO],
        [messages.BUTTON_EXPENSE_EDIT_CANCEL],
    )

def expense_edit_menu():
    return _keyboard(
        [messages.BUTTON_EXPENSE_EDIT_SHARE],
        [messages.BUTTON_EXPENSE_EDIT_ADD, messages.BUTTON_EXPENSE_EDIT_REMOVE],
        [messages.BUTTON_EXPENSE_EDIT_SAVE],
        [messages.BUTTON_EXPENSE_EDIT_CANCEL],
    )

def expense_edit_confirm_menu():
    return _keyboard([messages.BUTTON_EXPENSE_EDIT_CONFIRM], [messages.BUTTON_EXPENSE_EDIT_CANCEL])

def history_menu():
    keyboard = [
        [KeyboardButton(messages.BUTTON_HISTORY_MONTH)],
        [KeyboardButton(messages.BUTTON_HISTORY_CUSTOM)],
        [KeyboardButton(messages.BUTTON_HISTORY_ALL)],
        [KeyboardButton(messages.BUTTON_SEARCH_MY_TRANSACTION)],
        [KeyboardButton(messages.BUTTON_BACK)],
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        one_time_keyboard=False
    )

def profile_menu(has_email):
    """کیبورد صفحه پروفایل: افزودن یا تغییر ایمیل، و بازگشت."""
    title = messages.BUTTON_EMAIL_CHANGE if has_email else messages.BUTTON_EMAIL_ADD
    return _keyboard([title], [messages.BUTTON_BACK])

def email_change_menu():
    """کیبورد مرحله وارد کردن ایمیل جدید: فقط انصراف."""
    return _keyboard([messages.BUTTON_BACK])

def email_menu():
    """کیبورد مرحله ایمیل: امکان رد کردن."""
    return ReplyKeyboardMarkup([[KeyboardButton(messages.BUTTON_SKIP_EMAIL)]], resize_keyboard=True)