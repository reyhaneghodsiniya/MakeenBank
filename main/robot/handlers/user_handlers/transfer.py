"""انتقال وجه: اول شماره حساب مقصد، بعد مبلغ."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.states import TRANSFER_ACCOUNT, TRANSFER_AMOUNT
from main.robot.utils import normalize_number, parse_amount
from main.service.transactionservice import (
    InsufficientBalanceError,
    ReceiverNotFoundError,
    SelfTransferError,
)

FLOW_NAME = "transfer"


async def start_transfer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    await update.message.reply_text(messages.ASK_TRANSFER_ACCOUNT)
    return TRANSFER_ACCOUNT


async def receive_transfer_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    account_number = normalize_number(update.message.text)
    try:
        await context.bot_data["transaction_service"].find_receiver(
            context.user_data[SESSION_KEY], account_number
        )
    except ReceiverNotFoundError:
        await update.message.reply_text(messages.RECEIVER_NOT_FOUND)
        return TRANSFER_ACCOUNT
    except SelfTransferError:
        await update.message.reply_text(messages.SELF_TRANSFER)
        return TRANSFER_ACCOUNT

    context.user_data["receiver_account"] = account_number
    await update.message.reply_text(messages.ASK_TRANSFER_AMOUNT)
    return TRANSFER_AMOUNT


async def receive_transfer_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return TRANSFER_AMOUNT

    user_id = context.user_data[SESSION_KEY]
    user_service = context.bot_data["user_service"]
    try:
        await context.bot_data["transaction_service"].transfer(
            user_id, context.user_data["receiver_account"], amount
        )
    except InsufficientBalanceError:
        balance = await user_service.show_balance(user_id)
        await update.message.reply_text(messages.INSUFFICIENT_BALANCE.format(balance=f"{balance:,.2f}"))
        return TRANSFER_AMOUNT
    except ReceiverNotFoundError:
        # حساب مقصد بین دو مرحله غیرفعال شده است
        await update.message.reply_text(messages.RECEIVER_NOT_FOUND)
        return TRANSFER_ACCOUNT
    except ValueError:
        # باید بعد از exceptهای بالا بیاید، چون آن‌ها زیرمجموعه ValueError هستند
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return TRANSFER_AMOUNT

    context.user_data.pop(FLOW_KEY, None)
    balance = await user_service.show_balance(user_id)
    await update.message.reply_text(messages.TRANSFER_SUCCESS.format(balance=f"{balance:,.2f}"))
    return ConversationHandler.END
