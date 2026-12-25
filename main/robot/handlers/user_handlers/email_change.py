"""افزودن یا تغییر ایمیل، از داخل صفحه پروفایل."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication, current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import email_change_menu
from main.robot.states import PROFILE_EMAIL
from main.robot.utils import parse_email
from main.service.usersevice import EmailAlreadyUsedError

FLOW_NAME = "email_change"


async def start_email_change(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    await update.message.reply_text(messages.ASK_NEW_EMAIL, reply_markup=email_change_menu())
    return PROFILE_EMAIL


async def receive_new_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # اگر کاربر وسط کار، عملیات دیگری شروع یا لغو کرده، این گفتگو دیگر معتبر نیست
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    email = parse_email(update.message.text)
    if email is None:
        await update.message.reply_text(messages.INVALID_EMAIL)
        return PROFILE_EMAIL

    user_id = context.user_data[SESSION_KEY]
    user_service = context.bot_data["user_service"]

    # سرویس، ایمیل فعلی خود کاربر را هم «تکراری» حساب می‌کند؛ پس اول جدا بررسی می‌کنیم
    rows = await user_service.show_profile(user_id)
    current_email = rows[0][3]  # ستون چهارم get_profile ایمیل است
    if email == current_email:
        await update.message.reply_text(messages.SAME_EMAIL)
        return PROFILE_EMAIL

    try:
        await user_service.update_user_email(user_id, email)
    except EmailAlreadyUsedError:
        await update.message.reply_text(messages.EMAIL_ALREADY_USED)
        return PROFILE_EMAIL

    context.user_data.pop(FLOW_KEY, None)
    await update.message.reply_text(
        messages.EMAIL_SAVED.format(email=email), reply_markup=current_menu(context)
    )
    return ConversationHandler.END