from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.admin_handlers.common import check_admin_access
from main.robot.handlers.auth import SESSION_KEY
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.states import ADMIN_TRANSACTION_ID
from main.robot.utils import format_transaction, normalize_number, send_lines

FLOW_NAME = "search_transaction"


async def _send(update, transactions):
    if not transactions:
        await update.message.reply_text(messages.NO_TRANSACTIONS)
        return
    newest = sorted(transactions, key=lambda t: t.transaction_id, reverse=True)[:50]
    lines = [f"{format_transaction(t)} | کاربر {t.user_id}" for t in newest]
    await send_lines(update.message, "تراکنش‌ها (حداکثر ۵۰ مورد آخر):", lines)


async def show_all_transactions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin_access(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)
    service = context.bot_data["transaction_service"]
    await _send(update, await service.show_all_transactions(context.user_data[SESSION_KEY]))
    return ConversationHandler.END


async def show_recent_transactions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin_access(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)
    service = context.bot_data["transaction_service"]
    await _send(update, await service.show_recant_transactions(context.user_data[SESSION_KEY]))
    return ConversationHandler.END


async def start_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin_access(update, context):
        return ConversationHandler.END
    context.user_data[FLOW_KEY] = FLOW_NAME
    await update.message.reply_text(messages.ASK_TRANSACTION_ID)
    return ADMIN_TRANSACTION_ID


async def receive_transaction_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_admin_access(update, context):
        return ConversationHandler.END

    raw = normalize_number(update.message.text)
    transaction = None
    # ستون transaction_id از نوع INT است؛ عدد خیلی بزرگ را به دیتابیس نمی‌فرستیم
    if raw.isdecimal() and len(raw) <= 9:
        service = context.bot_data["transaction_service"]
        transaction = await service.search_transaction(context.user_data[SESSION_KEY], int(raw))
    if transaction is None:
        await update.message.reply_text(messages.TRANSACTION_NOT_FOUND)
        return ADMIN_TRANSACTION_ID

    context.user_data.pop(FLOW_KEY, None)
    await update.message.reply_text(f"{format_transaction(transaction)} | کاربر {transaction.user_id}")
    return ConversationHandler.END
