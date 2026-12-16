"""واریز: کاربر مبلغ می‌فرستد و به موجودی حسابش اضافه می‌شود."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.states import DEPOSIT_AMOUNT
from main.robot.utils import parse_amount

FLOW_NAME = "deposit"


async def start_deposit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ورود به گفتگو: فقط کاربر واردشده می‌تواند واریز کند."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    await update.message.reply_text(messages.ASK_DEPOSIT_AMOUNT)
    return DEPOSIT_AMOUNT


async def receive_deposit_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # اگر نشست عوض شده (مثلاً /start زده شد)، این گفتگوی قدیمی دیگر معتبر نیست
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return DEPOSIT_AMOUNT

    user_id = context.user_data[SESSION_KEY]
    transaction_service = context.bot_data["transaction_service"]
    user_service = context.bot_data["user_service"]

    try:
        await transaction_service.deposit(user_id, amount)
    except ValueError:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return DEPOSIT_AMOUNT

    context.user_data.pop(FLOW_KEY, None)
    balance = await user_service.show_balance(user_id)
    await update.message.reply_text(messages.DEPOSIT_SUCCESS.format(balance=f"{balance:,.2f}"))
    return ConversationHandler.END