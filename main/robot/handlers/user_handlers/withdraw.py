"""برداشت: کاربر مبلغ می‌فرستد و از موجودی حسابش کم می‌شود."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.states import WITHDRAW_AMOUNT
from main.robot.utils import parse_amount
from main.service.transactionservice import InsufficientBalanceError

FLOW_NAME = "withdraw"


async def start_withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ورود به گفتگو: فقط کاربر واردشده می‌تواند برداشت کند."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    await update.message.reply_text(messages.ASK_WITHDRAW_AMOUNT)
    return WITHDRAW_AMOUNT


async def receive_withdraw_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # اگر نشست عوض شده (مثلاً /start زده شد)، این گفتگوی قدیمی دیگر معتبر نیست
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return WITHDRAW_AMOUNT

    user_id = context.user_data[SESSION_KEY]
    transaction_service = context.bot_data["transaction_service"]
    user_service = context.bot_data["user_service"]

    try:
        await transaction_service.withdraw(user_id, amount)
    except InsufficientBalanceError:
        # موجودی کم است؛ کاربر می‌تواند مبلغ کمتری بفرستد یا لغو کند
        balance = await user_service.show_balance(user_id)
        await update.message.reply_text(
            messages.INSUFFICIENT_BALANCE.format(balance=f"{balance:,.2f}")
        )
        return WITHDRAW_AMOUNT
    except ValueError:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return WITHDRAW_AMOUNT

    context.user_data.pop(FLOW_KEY, None)
    balance = await user_service.show_balance(user_id)
    await update.message.reply_text(messages.WITHDRAW_SUCCESS.format(balance=f"{balance:,.2f}"))
    return ConversationHandler.END