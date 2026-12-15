from telegram import Update
from telegram.ext import ContextTypes

from main.robot import messages


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_service = context.bot_data["user_service"]
    telegram_id = update.effective_user.id

    _, status = await user_service.check_user_for_login(telegram_id)

    await update.message.reply_text(messages.WELCOME)

    if status == "register":
        await update.message.reply_text(messages.NOT_REGISTERED)
    elif status == "inactive":
        await update.message.reply_text(messages.ACCOUNT_INACTIVE)
    elif status == "login":
        await update.message.reply_text(messages.ASK_PIN)