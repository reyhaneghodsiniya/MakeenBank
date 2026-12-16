from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.utils import format_transaction, send_lines


async def show_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)
    transactions = await context.bot_data["transaction_service"].show_user_transactions(
        context.user_data[SESSION_KEY]
    )
    if not transactions:
        await update.message.reply_text(messages.NO_TRANSACTIONS)
    else:
        lines = [format_transaction(t) for t in transactions[:20]]
        await send_lines(update.message, messages.HISTORY_TITLE, lines)
    return ConversationHandler.END
