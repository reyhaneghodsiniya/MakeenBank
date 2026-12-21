"""ثبت دنگ جدید: سهم خودت، بعد شرکت‌کننده‌ها یکی‌یکی (شماره حساب + سهم)، بعد تأیید.

مبلغ کل را کاربر نمی‌دهد؛ جمع سهم‌ها (با سهم خود سازنده) می‌شود مبلغ کل.
پیش‌نویس دنگ در context.user_data[DRAFT_KEY] می‌ماند تا کاربر تأیید کند؛ تا آن لحظه به دیتابیس نمی‌رود.
"""

from decimal import Decimal

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication, current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import (
    expense_cancel_menu,
    expense_confirm_menu,
    expense_menu,
    expense_participants_menu,
)
from main.robot.states import EXPENSE_ACCOUNT, EXPENSE_AMOUNT, EXPENSE_CONFIRM, EXPENSE_OWN_SHARE
from main.robot.utils import normalize_number, parse_amount
from main.service.transactionservice import (
    InsufficientBalanceError,
    ReceiverNotFoundError,
    SelfTransferError,
)

FLOW_NAME = "expense_new"
DRAFT_KEY = "expense_draft"
MAX_PARTICIPANTS = 10  # با خود سازنده؛ برای جلوگیری از دنگ‌های خیلی بزرگ (و ایمیل‌های زیاد)


def build_expense_users(participants):
    """لیست شرکت‌کننده‌ها را به فرمتی که ExpenseService.create_expense می‌خواهد تبدیل می‌کند.

    فرمت فعلی سرویس: [{"user_id": ..., "amount": Decimal}, ...]
    سرویس هر کلید را مستقیم به‌عنوان ستون دیتابیس درج می‌کند، پس نباید کلید اضافه (مثل account_number) برود.
    اگر فرمت سرویس عوض شد، فقط همین تابع را عوض کنید.
    """
    return [{"user_id": p["user_id"], "amount": p["amount"]} for p in participants]


def _summary(participants):
    """متن لیست شرکت‌کننده‌ها و جمع کل."""
    lines = []
    for p in participants:
        who = messages.EXPENSE_YOU if p["account_number"] is None else p["account_number"]
        lines.append(f"• {who}: {p['amount']:,.2f}")
    total = sum((p["amount"] for p in participants), Decimal("0"))
    return "\n".join(lines), total


async def _stale(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه از یک صفحه قدیمی مانده؛ کاربر را به منوی اصلی می‌بریم."""
    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop(DRAFT_KEY, None)
    await update.message.reply_text(messages.BACK_TO_MENU, reply_markup=current_menu(context))
    return ConversationHandler.END


def _draft(context):
    """پیش‌نویس دنگ را برمی‌گرداند، یا None اگر این گفتگو فعال نیست."""
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return None
    return context.user_data.get(DRAFT_KEY)


async def start_expense_new(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    context.user_data[DRAFT_KEY] = {"participants": [], "pending": None}
    await update.message.reply_text(messages.ASK_EXPENSE_OWN_SHARE, reply_markup=expense_cancel_menu())
    return EXPENSE_OWN_SHARE


async def receive_expense_own_share(update: Update, context: ContextTypes.DEFAULT_TYPE):
    draft = _draft(context)
    if draft is None:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return EXPENSE_OWN_SHARE

    # سهم سازنده: account_number=None یعنی «خود کاربر»
    draft["participants"] = [{"user_id": context.user_data[SESSION_KEY], "account_number": None, "amount": amount}]
    await update.message.reply_text(messages.ASK_EXPENSE_FIRST_ACCOUNT, reply_markup=expense_cancel_menu())
    return EXPENSE_ACCOUNT


async def receive_expense_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    draft = _draft(context)
    if draft is None:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    participants = draft["participants"]
    if len(participants) >= MAX_PARTICIPANTS:
        await update.message.reply_text(
            messages.EXPENSE_TOO_MANY.format(max=MAX_PARTICIPANTS), reply_markup=expense_participants_menu()
        )
        return EXPENSE_ACCOUNT

    account_number = normalize_number(update.message.text)
    try:
        receiver = await context.bot_data["transaction_service"].find_receiver(
            context.user_data[SESSION_KEY], account_number
        )
    except ReceiverNotFoundError:
        await update.message.reply_text(messages.EXPENSE_ACCOUNT_NOT_FOUND)
        return EXPENSE_ACCOUNT
    except SelfTransferError:
        await update.message.reply_text(messages.EXPENSE_SELF_ACCOUNT)
        return EXPENSE_ACCOUNT

    if any(p["user_id"] == receiver.user_id for p in participants):
        await update.message.reply_text(messages.EXPENSE_ALREADY_ADDED)
        return EXPENSE_ACCOUNT

    draft["pending"] = {"user_id": receiver.user_id, "account_number": account_number}
    await update.message.reply_text(
        messages.ASK_EXPENSE_AMOUNT.format(account_number=account_number), reply_markup=expense_cancel_menu()
    )
    return EXPENSE_AMOUNT


async def receive_expense_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    draft = _draft(context)
    if draft is None:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    pending = draft.get("pending")
    if pending is None:
        await update.message.reply_text(messages.ASK_EXPENSE_FIRST_ACCOUNT)
        return EXPENSE_ACCOUNT

    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return EXPENSE_AMOUNT

    draft["participants"].append({**pending, "amount": amount})
    draft["pending"] = None
    lines, total = _summary(draft["participants"])
    await update.message.reply_text(
        messages.EXPENSE_PROGRESS.format(lines=lines, total=f"{total:,.2f}"),
        reply_markup=expense_participants_menu(),
    )
    return EXPENSE_ACCOUNT


async def finish_expense_participants(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «پایان انتخاب شرکت‌کننده‌ها»: خلاصه را نشان می‌دهد و تأیید می‌خواهد."""
    draft = _draft(context)
    if draft is None:
        return await _stale(update, context)
    if not await check_authentication(update, context):
        return ConversationHandler.END

    if not draft["participants"]:
        # هنوز سهم خودش را نداده
        await update.message.reply_text(messages.ASK_EXPENSE_OWN_SHARE, reply_markup=expense_cancel_menu())
        return EXPENSE_OWN_SHARE
    if draft["pending"] is not None:
        # وسط وارد کردن سهم یک شرکت‌کننده است
        await update.message.reply_text(
            messages.ASK_EXPENSE_AMOUNT.format(account_number=draft["pending"]["account_number"]),
            reply_markup=expense_cancel_menu(),
        )
        return EXPENSE_AMOUNT
    if len(draft["participants"]) < 2:
        await update.message.reply_text(messages.EXPENSE_NEED_PARTICIPANT, reply_markup=expense_cancel_menu())
        return EXPENSE_ACCOUNT

    lines, total = _summary(draft["participants"])
    await update.message.reply_text(
        messages.EXPENSE_SUMMARY.format(lines=lines, total=f"{total:,.2f}"),
        reply_markup=expense_confirm_menu(),
    )
    return EXPENSE_CONFIRM


async def remind_expense_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """در مرحله تأیید، هر متن دیگری را رد می‌کند و دکمه‌ها را یادآوری می‌کند."""
    if _draft(context) is None:
        return ConversationHandler.END
    await update.message.reply_text(messages.EXPENSE_USE_BUTTONS, reply_markup=expense_confirm_menu())
    return EXPENSE_CONFIRM


async def confirm_expense(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «تأیید و ثبت دنگ»: دنگ را در سرویس ثبت می‌کند."""
    draft = _draft(context)
    if draft is None:
        return await _stale(update, context)
    if not await check_authentication(update, context):
        return ConversationHandler.END

    participants = draft["participants"]
    if len(participants) < 2 or draft["pending"] is not None:
        # تأیید نباید قبل از کامل شدن لیست ممکن باشد (مثلاً دکمه قدیمی)
        return await _stale(update, context)

    _, total = _summary(participants)
    user_id = context.user_data[SESSION_KEY]
    try:
        expense_id = await context.bot_data["expense_service"].create_expense(
            user_id, total, build_expense_users(participants)
        )
    except InsufficientBalanceError:
        balance = await context.bot_data["user_service"].show_balance(user_id)
        await update.message.reply_text(
            messages.EXPENSE_INSUFFICIENT.format(total=f"{total:,.2f}", balance=f"{balance:,.2f}"),
            reply_markup=expense_confirm_menu(),
        )
        return EXPENSE_CONFIRM
    except ValueError:
        # باید بعد از InsufficientBalanceError بیاید، چون آن زیرمجموعه ValueError است
        context.user_data.pop(FLOW_KEY, None)
        context.user_data.pop(DRAFT_KEY, None)
        await update.message.reply_text(messages.EXPENSE_INVALID, reply_markup=expense_menu())
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop(DRAFT_KEY, None)
    balance = await context.bot_data["user_service"].show_balance(user_id)
    await update.message.reply_text(
        messages.EXPENSE_CREATED.format(expense_id=expense_id, total=f"{total:,.2f}", balance=f"{balance:,.2f}"),
        reply_markup=expense_menu(),
    )
    return ConversationHandler.END


async def cancel_expense_new(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «لغو دنگ»: پیش‌نویس را دور می‌ریزد و به منوی دنگ برمی‌گردد."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop(DRAFT_KEY, None)
    await update.message.reply_text(messages.EXPENSE_CANCELLED, reply_markup=expense_menu())
    return ConversationHandler.END