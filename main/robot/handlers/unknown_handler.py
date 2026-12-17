from telegram import Update
from telegram.ext import ContextTypes

from main.robot import messages


async def unknown_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(messages.USE_MENU)
