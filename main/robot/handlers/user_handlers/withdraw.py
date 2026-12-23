"""برداشت: اول دسته‌بندی، بعد مبلغ."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication, current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import withdraw_amount_menu, withdraw_category_menu
from main.robot.states import WITHDRAW_AMOUNT, WITHDRAW_CATEGORY
from main.robot.utils import parse_amount
from main.service.transactionservice import InsufficientBalanceError

FLOW_NAME = "withdraw"
CATEGORY_KEY = "withdraw_category"


async def start_withdraw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ورود به گفتگو: دسته‌بندی را می‌پرسد."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    context.user_data.pop(CATEGORY_KEY, None)
    await update.message.reply_text(
        messages.ASK_WITHDRAW_CATEGORY, reply_markup=withdraw_category_menu()
    )
    return WITHDRAW_CATEGORY


async def receive_withdraw_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # اگر نشست عوض شده (مثلاً /start زده شد)، این گفتگوی قدیمی دیگر معتبر نیست
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    # متن دکمه (فارسی) را به کلید بک‌اند (انگلیسی) تبدیل می‌کنیم
    keys = {title: key for key, title in messages.WITHDRAW_CATEGORIES.items()}
    category = keys.get(update.message.text)
    if category is None:
        await update.message.reply_text(messages.INVALID_CATEGORY)
        return WITHDRAW_CATEGORY

    context.user_data[CATEGORY_KEY] = category
    await update.message.reply_text(
        messages.ASK_WITHDRAW_AMOUNT, reply_markup=withdraw_amount_menu()
    )
    return WITHDRAW_AMOUNT


async def receive_withdraw_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
        await transaction_service.withdraw(user_id, amount, context.user_data[CATEGORY_KEY])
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
    context.user_data.pop(CATEGORY_KEY, None)
    balance = await user_service.show_balance(user_id)
    await update.message.reply_text(
        messages.WITHDRAW_SUCCESS.format(balance=f"{balance:,.2f}"),
        reply_markup=current_menu(context),
    )
    return ConversationHandler.END


async def back_to_withdraw_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """از مرحله مبلغ به انتخاب دسته‌بندی برمی‌گردد."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        # این دکمه از یک صفحه قدیمی مانده؛ کاربر را به منوی اصلی می‌بریم
        context.user_data.pop(FLOW_KEY, None)
        await update.message.reply_text(messages.BACK_TO_MENU, reply_markup=current_menu(context))
        return ConversationHandler.END

    return await start_withdraw(update, context)