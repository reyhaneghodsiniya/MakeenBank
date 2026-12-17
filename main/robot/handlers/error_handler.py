import logging

from telegram import Update
from telegram.ext import ContextTypes

from main.robot import messages

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    # علت واقعی خطا را فقط در لاگ می‌نویسیم، نه برای کاربر
    logger.error("Unhandled exception", exc_info=context.error)

    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(messages.GENERIC_ERROR)