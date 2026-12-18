from telegram import ReplyKeyboardRemove, Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, current_menu

FLOW_KEY = "flow"


async def cancel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/cancel: عملیات نیمه‌کاره (مثل واریز) را لغو می‌کند، ولی کاربر وارد حسابش می‌ماند."""
    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop("history_start_date", None)
    menu = current_menu(context) if SESSION_KEY in context.user_data else None
    await update.message.reply_text(messages.CANCELLED, reply_markup=menu)
    return ConversationHandler.END


async def logout_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(messages.LOGGED_OUT, reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END
