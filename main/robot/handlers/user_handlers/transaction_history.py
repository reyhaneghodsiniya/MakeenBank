
from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication,current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import history_menu
from main.robot.states import HISTORY_START_DATE, HISTORY_END_DATE, USER_TRANSACTION_ID
from main.robot.utils import format_transaction, send_lines, normalize_number


HISTORY_FLOW = "history_custom_range"
HISTORY_START_DATE_KEY = "history_start_date"


async def _send_history(update, transactions):
    """نمایش نتیجه تاریخچه تراکنش‌ها."""

    if not transactions:
        await update.effective_message.reply_text(messages.NO_TRANSACTIONS)
        return

    lines = [format_transaction(t) for t in transactions]
    await send_lines(update.effective_message, messages.HISTORY_TITLE, lines)


async def start_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """نمایش منوی انتخاب بازه تاریخچه."""

    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)

    await update.effective_message.reply_text(
        messages.HISTORY_TITLE,
        reply_markup=history_menu()
    )

    return ConversationHandler.END


async def show_month_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """نمایش تراکنش‌های یک ماه اخیر."""

    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)

    service = context.bot_data["transaction_service"]
    user_id = context.user_data[SESSION_KEY]

    transactions = await service.show_user_transactions(user_id)

    await _send_history(update, transactions)

    return ConversationHandler.END


async def show_all_user_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """نمایش تمام تراکنش‌های کاربر."""

    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)

    service = context.bot_data["transaction_service"]
    user_id = context.user_data[SESSION_KEY]

    transactions = await service.show_user_all_transactions(user_id)

    await _send_history(update, transactions)

    return ConversationHandler.END


async def start_custom_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """شروع دریافت بازه تاریخی دلخواه."""

    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = HISTORY_FLOW
    context.user_data.pop(HISTORY_START_DATE_KEY, None)

    await update.effective_message.reply_text(
        messages.ASK_HISTORY_START_DATE
    )

    return HISTORY_START_DATE


async def receive_history_start_date(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """دریافت تاریخ شروع."""

    if context.user_data.get(FLOW_KEY) != HISTORY_FLOW:
        return ConversationHandler.END

    if not await check_authentication(update, context):
        return ConversationHandler.END

    try:
        start_date = datetime.strptime(
            normalize_number(update.effective_message.text),
            "%Y-%m-%d"
        ).date()

    except ValueError:
        await update.effective_message.reply_text(
            messages.INVALID_HISTORY_DATE
        )
        return HISTORY_START_DATE

    context.user_data[HISTORY_START_DATE_KEY] = start_date

    await update.effective_message.reply_text(
        messages.ASK_HISTORY_END_DATE
    )

    return HISTORY_END_DATE


async def receive_history_end_date(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    """دریافت تاریخ پایان و نمایش تاریخچه."""

    if context.user_data.get(FLOW_KEY) != HISTORY_FLOW:
        return ConversationHandler.END

    if not await check_authentication(update, context):
        return ConversationHandler.END

    try:
        end_date = datetime.strptime(
            normalize_number(update.effective_message.text),
            "%Y-%m-%d"
        ).date()

    except ValueError:
        await update.effective_message.reply_text(
            messages.INVALID_HISTORY_DATE
        )
        return HISTORY_END_DATE

    start_date = context.user_data[HISTORY_START_DATE_KEY]

    if end_date < start_date:
        await update.effective_message.reply_text(
            messages.INVALID_HISTORY_RANGE
        )
        return HISTORY_END_DATE

    service = context.bot_data["transaction_service"]
    user_id = context.user_data[SESSION_KEY]

    transactions = await service.show_user_transaction_by_date_range(
        user_id,
        start_date,
        end_date
    )

    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop(HISTORY_START_DATE_KEY, None)

    await _send_history(update, transactions)

    return ConversationHandler.END


USER_SEARCH_FLOW = "user_search_transaction"


async def start_user_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """شروع جستجوی تراکنش با شماره."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = USER_SEARCH_FLOW
    await update.effective_message.reply_text(messages.ASK_TRANSACTION_ID)
    return USER_TRANSACTION_ID


async def receive_user_transaction_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دریافت شماره تراکنش و نمایش آن (فقط اگر مال خود کاربر باشد)."""
    if context.user_data.get(FLOW_KEY) != USER_SEARCH_FLOW:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    raw = normalize_number(update.effective_message.text)
    transaction = None
    # ستون transaction_id از نوع INT است؛ عدد خیلی بزرگ را به دیتابیس نمی‌فرستیم
    if raw.isdecimal() and len(raw) <= 9:
        service = context.bot_data["transaction_service"]
        user_id = context.user_data[SESSION_KEY]
        transaction = await service.show_user_transaction_by_id(user_id, int(raw))

    if transaction is None:
        await update.effective_message.reply_text(messages.TRANSACTION_NOT_FOUND)
        return USER_TRANSACTION_ID

    context.user_data.pop(FLOW_KEY, None)
    await update.effective_message.reply_text(format_transaction(transaction))
    return ConversationHandler.END


async def back_to_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بازگشت از منوی تاریخچه به منوی اصلی."""

    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop(HISTORY_START_DATE_KEY, None)

    await update.effective_message.reply_text(
        messages.BACK_TO_MENU,
        reply_markup=current_menu(context)
    )

    return ConversationHandler.END