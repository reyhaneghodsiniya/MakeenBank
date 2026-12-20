"""پرداخت: اول نوع پرداخت، بعد مبلغ."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication, current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import payment_menu,payment_amount_menu
from main.robot.states import PAYMENT_AMOUNT, PAYMENT_CATEGORY
from main.robot.utils import parse_amount
from main.service.transactionservice import InsufficientBalanceError

FLOW_NAME = "payment"


async def start_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    await update.message.reply_text(messages.ASK_PAYMENT_CATEGORY, reply_markup=payment_menu())
    return PAYMENT_CATEGORY


async def receive_payment_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    titles = {title: key for key, title in messages.PAYMENT_CATEGORIES.items()}
    category = titles.get(update.message.text)
    if category is None:
        await update.message.reply_text(messages.INVALID_CATEGORY)
        return PAYMENT_CATEGORY

    context.user_data["payment_category"] = category
    await update.message.reply_text(messages.ASK_PAYMENT_AMOUNT, reply_markup=payment_amount_menu())
    return PAYMENT_AMOUNT


async def receive_payment_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return PAYMENT_AMOUNT

    user_id = context.user_data[SESSION_KEY]
    user_service = context.bot_data["user_service"]
    try:
        await context.bot_data["transaction_service"].payment(
            user_id, amount, context.user_data["payment_category"]
        )
    except InsufficientBalanceError:
        balance = await user_service.show_balance(user_id)
        await update.message.reply_text(messages.INSUFFICIENT_BALANCE.format(balance=f"{balance:,.2f}"))
        return PAYMENT_AMOUNT
    except ValueError:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return PAYMENT_AMOUNT

    context.user_data.pop(FLOW_KEY, None)
    balance = await user_service.show_balance(user_id)
    await update.message.reply_text(
        messages.PAYMENT_SUCCESS.format(balance=f"{balance:,.2f}"),
        reply_markup=current_menu(context),
    )
    return ConversationHandler.END

async def back_to_payment_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """از مرحله مبلغ به منوی نوع پرداخت برمی‌گردد (نه به منوی اصلی)."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        # این دکمه از یک صفحه قدیمی مانده؛ کاربر را به منوی اصلی می‌بریم
        context.user_data.pop(FLOW_KEY, None)
        await update.message.reply_text(messages.BACK_TO_MENU, reply_markup=current_menu(context))
        return ConversationHandler.END

    context.user_data.pop("payment_category", None)
    await update.message.reply_text(messages.ASK_PAYMENT_CATEGORY, reply_markup=payment_menu())
    return PAYMENT_CATEGORY