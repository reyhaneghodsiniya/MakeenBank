"""ثبت‌نام در دو مرحله: اول ایمیل (REGISTER_EMAIL)، بعد PIN ده‌رقمی (REGISTER_PIN).

ایمیل را اول می‌گیریم و موقتاً در context.user_data نگه می‌داریم؛ PIN آخر می‌آید تا
همان لحظه که رسید، حساب ساخته شود و PIN هیچ‌جا نگه داشته نشود.
"""

import logging

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY
from main.robot.keyboards.user_menu import email_menu, user_menu
from main.robot.states import REGISTER_EMAIL, REGISTER_PIN
from main.robot.utils import parse_email
from main.service.usersevice import EmailAlreadyUsedError

logger = logging.getLogger(__name__)

EMAIL_KEY = "register_email"  # ایمیل تأییدشده، تا رسیدن PIN در user_data می‌ماند


async def receive_register_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حالت REGISTER_EMAIL: ایمیل را اعتبارسنجی می‌کند و می‌رود سراغ PIN."""
    email = parse_email(update.message.text)
    if email is None:
        await update.message.reply_text(messages.INVALID_EMAIL)
        return REGISTER_EMAIL

    context.user_data[EMAIL_KEY] = email
    await update.message.reply_text(messages.ASK_REGISTER_PIN)
    return REGISTER_PIN


async def receive_register_pin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_service = context.bot_data["user_service"]
    telegram_id = update.effective_user.id
    pin = update.message.text.strip()

    # PIN محرمانه است؛ پیامش را از چت پاک می‌کنیم
    try:
        await update.message.delete()
    except Exception:
        logger.warning("Could not delete the PIN message")

    # اگر ایمیل در دست نیست (مثلاً ربات وسط ثبت‌نام ری‌استارت شده)، از مرحله ایمیل شروع می‌کنیم
    email = context.user_data.get(EMAIL_KEY)
    if email is None:
        await update.effective_chat.send_message(messages.REGISTER_EMAIL_LOST)
        return REGISTER_EMAIL

    if not pin.isdigit() or len(pin) != 10:
        await update.effective_chat.send_message(messages.INVALID_PIN_FORMAT)
        return REGISTER_PIN

    try:
        account_number = await user_service.register(telegram_id, pin, email)
    except EmailAlreadyUsedError:
        # باید قبل از ValueError بیاید، چون EmailAlreadyUsedError زیرمجموعه ValueError است
        context.user_data.pop(EMAIL_KEY, None)
        await update.effective_chat.send_message(messages.EMAIL_ALREADY_USED)
        return REGISTER_EMAIL
    except ValueError:
        # تنها حالت واقعی: این تلگرام‌آیدی همین حالا ثبت‌نام شده (مثلاً دو بار پشت‌سرهم ارسال شد)
        await update.effective_chat.send_message(messages.ALREADY_REGISTERED)
        return ConversationHandler.END

    # بعد از ثبت‌نام، کاربر را مستقیم وارد حساب می‌کنیم (PIN را همین حالا خودش ساخته)
    user, _ = await user_service.check_user_for_login(telegram_id)
    context.user_data.clear()
    context.user_data[SESSION_KEY] = user.user_id
    context.user_data["role"] = user.role

    await update.effective_chat.send_message(
        messages.REGISTER_SUCCESS.format(account_number=account_number),
        reply_markup=user_menu(),
    )
    return ConversationHandler.END