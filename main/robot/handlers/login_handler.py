"""حالت LOGIN_PIN: کاربر ثبت‌نام‌شده PIN می‌فرستد و وارد حساب می‌شود."""

import logging

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY
from main.robot.keyboards.user_menu import user_menu
from main.robot.states import LOGIN_PIN

logger = logging.getLogger(__name__)

MAX_LOGIN_ATTEMPTS = 3


async def receive_login_pin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_service = context.bot_data["user_service"]
    pin = update.message.text.strip()

    # PIN یک اطلاعات محرمانه است؛ پیامش را از چت پاک می‌کنیم
    try:
        await update.message.delete()
    except Exception:
        logger.warning("Could not delete the PIN message")

    # قالب PIN را قبل از رفتن سراغ دیتابیس چک می‌کنیم (این حالت از تلاش‌ها کم نمی‌کند)
    if not pin.isdigit() or len(pin) != 10:
        await update.effective_chat.send_message(messages.INVALID_PIN_FORMAT)
        return LOGIN_PIN

    try:
        user = await user_service.login(update.effective_user.id, pin)
    except ValueError:
        attempts = context.user_data.get("login_attempts", 0) + 1
        context.user_data["login_attempts"] = attempts

        if attempts >= MAX_LOGIN_ATTEMPTS:
            context.user_data.clear()
            await update.effective_chat.send_message(messages.TOO_MANY_ATTEMPTS)
            return ConversationHandler.END

        remaining = MAX_LOGIN_ATTEMPTS - attempts
        await update.effective_chat.send_message(messages.WRONG_PIN.format(remaining=remaining))
        return LOGIN_PIN

    # ورود موفق: نشست را ذخیره می‌کنیم تا check_authentication بتواند آن را ببیند
    context.user_data.clear()
    context.user_data[SESSION_KEY] = user.user_id
    context.user_data["role"] = user.role

    # منوی ادمین هنوز نوشته نشده؛ فعلاً فقط کاربر عادی منو می‌گیرد
    if user.role == "admin":
        await update.effective_chat.send_message(messages.LOGIN_SUCCESS)
    else:
        await update.effective_chat.send_message(messages.LOGIN_SUCCESS, reply_markup=user_menu())

    return ConversationHandler.END