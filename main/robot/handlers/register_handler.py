"""حالت REGISTER_PIN: کاربر تازه یک PIN ده‌رقمی می‌فرستد و حساب ساخته می‌شود."""

import logging

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY
from main.robot.keyboards.user_menu import user_menu
from main.robot.states import REGISTER_PIN

logger = logging.getLogger(__name__)


async def receive_register_pin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_service = context.bot_data["user_service"]
    telegram_id = update.effective_user.id
    pin = update.message.text.strip()

    # PIN محرمانه است؛ پیامش را از چت پاک می‌کنیم
    try:
        await update.message.delete()
    except Exception:
        logger.warning("Could not delete the PIN message")

    if not pin.isdigit() or len(pin) != 10:
        await update.effective_chat.send_message(messages.INVALID_PIN_FORMAT)
        return REGISTER_PIN

    try:
        account_number = await user_service.register(telegram_id, pin)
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