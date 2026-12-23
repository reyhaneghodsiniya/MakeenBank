"""دنگ‌هایی که خود کاربر ساخته است: مشاهده و حذف (ویرایش در قدم بعد)."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication, current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import expense_delete_cancel_menu, expense_delete_confirm_menu, expense_menu
from main.robot.states import EXPENSE_DELETE_CONFIRM, EXPENSE_DELETE_ID
from main.robot.utils import normalize_number, send_lines

DELETE_FLOW = "expense_delete"
DELETE_KEY = "expense_delete_id"  # شماره دنگی که منتظر تأیید حذف است


async def _account_number(context, user_id):
    """شماره حساب یک کاربر را از روی user_id برمی‌گرداند."""
    profile = await context.bot_data["user_service"].show_profile(user_id)
    return profile[0][0]  # ستون اول پروفایل، شماره حساب است


async def _expense_lines(context, expense, creator_id):
    """خط‌های متن یک دنگ: عنوان و بعد هر شرکت‌کننده."""
    participants = await context.bot_data["expense_service"].show_participants_expense(
        creator_id, expense.expense_id
    )
    lines = [
        messages.MY_EXPENSE_HEADER.format(
            expense_id=expense.expense_id,
            total=f"{expense.total_amount:,.2f}",
            created_at=f"{expense.created_at:%Y-%m-%d %H:%M}",
        )
    ]
    for p in participants:
        if p.user_id == creator_id:
            who, status = messages.EXPENSE_YOU, messages.MY_EXPENSE_OWN
        else:
            who = await _account_number(context, p.user_id)
            status = messages.MY_EXPENSE_PAID if p.is_paid else messages.MY_EXPENSE_UNPAID
        lines.append(messages.MY_EXPENSE_LINE.format(who=who, amount=f"{p.amount:,.2f}", status=status))
    return lines


async def _my_expenses(context, user_id):
    """فقط دنگ‌هایی که خود کاربر ساخته، جدیدترین اول."""
    # سرویس همه دنگ‌هایی را می‌دهد که کاربر در آن‌ها حضور دارد
    expenses = await context.bot_data["expense_service"].show_user_expense_id(user_id)
    return sorted((e for e in expenses if e.creator_id == user_id), key=lambda e: e.expense_id, reverse=True)


async def _send_expenses(update, context, expenses, user_id):
    lines = []
    for expense in expenses:
        lines.extend(await _expense_lines(context, expense, user_id))
    await send_lines(update.message, messages.MY_EXPENSES_TITLE, lines)


async def show_my_expenses(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «دنگ‌های من»."""
    if not await check_authentication(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)
    user_id = context.user_data[SESSION_KEY]

    mine = await _my_expenses(context, user_id)
    if not mine:
        await update.message.reply_text(messages.MY_EXPENSES_EMPTY, reply_markup=expense_menu())
        return ConversationHandler.END

    await _send_expenses(update, context, mine, user_id)
    return ConversationHandler.END


def _clear_delete(context):
    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop(DELETE_KEY, None)


async def start_expense_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «حذف دنگ»: دنگ‌های خود کاربر را نشان می‌دهد و شماره را می‌پرسد."""
    if not await check_authentication(update, context):
        return ConversationHandler.END
    _clear_delete(context)
    user_id = context.user_data[SESSION_KEY]

    mine = await _my_expenses(context, user_id)
    if not mine:
        await update.message.reply_text(messages.MY_EXPENSES_EMPTY, reply_markup=expense_menu())
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = DELETE_FLOW
    await _send_expenses(update, context, mine, user_id)
    await update.message.reply_text(messages.ASK_EXPENSE_DELETE_ID, reply_markup=expense_delete_cancel_menu())
    return EXPENSE_DELETE_ID


async def receive_expense_delete_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حالت EXPENSE_DELETE_ID: شماره دنگ را بررسی می‌کند و تأیید می‌خواهد."""
    if context.user_data.get(FLOW_KEY) != DELETE_FLOW:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END
    user_id = context.user_data[SESSION_KEY]

    raw = normalize_number(update.message.text).lstrip("#")
    mine = {e.expense_id: e for e in await _my_expenses(context, user_id)}
    if not (raw.isascii() and raw.isdigit()) or int(raw) not in mine:
        await update.message.reply_text(messages.EXPENSE_DELETE_INVALID_ID)
        return EXPENSE_DELETE_ID

    expense = mine[int(raw)]
    participants = await context.bot_data["expense_service"].show_participants_expense(user_id, expense.expense_id)
    if any(p.is_paid and p.user_id != user_id for p in participants):
        await update.message.reply_text(messages.EXPENSE_DELETE_HAS_PAID)
        return EXPENSE_DELETE_ID

    context.user_data[DELETE_KEY] = expense.expense_id
    await update.message.reply_text(
        messages.EXPENSE_DELETE_SUMMARY.format(expense_id=expense.expense_id, total=f"{expense.total_amount:,.2f}"),
        reply_markup=expense_delete_confirm_menu(),
    )
    return EXPENSE_DELETE_CONFIRM


async def remind_expense_delete_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != DELETE_FLOW:
        return ConversationHandler.END
    await update.message.reply_text(messages.EXPENSE_DELETE_USE_BUTTONS, reply_markup=expense_delete_confirm_menu())
    return EXPENSE_DELETE_CONFIRM


async def confirm_expense_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «تأیید حذف»."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    expense_id = context.user_data.get(DELETE_KEY)
    if context.user_data.get(FLOW_KEY) != DELETE_FLOW or expense_id is None:
        # دکمه از یک صفحه قدیمی مانده
        _clear_delete(context)
        await update.message.reply_text(messages.BACK_TO_MENU, reply_markup=current_menu(context))
        return ConversationHandler.END

    user_id = context.user_data[SESSION_KEY]
    _clear_delete(context)
    try:
        await context.bot_data["expense_service"].delete_expense(user_id, expense_id)
    except ValueError:
        # دنگ دیگر وجود ندارد، یا در این فاصله کسی سهمش را پرداخته است
        await update.message.reply_text(messages.EXPENSE_DELETE_FAILED, reply_markup=expense_menu())
        return ConversationHandler.END

    balance = await context.bot_data["user_service"].show_balance(user_id)
    await update.message.reply_text(
        messages.EXPENSE_DELETED.format(expense_id=expense_id, balance=f"{balance:,.2f}"),
        reply_markup=expense_menu(),
    )
    return ConversationHandler.END


async def cancel_expense_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «انصراف از حذف»."""
    if not await check_authentication(update, context):
        return ConversationHandler.END
    _clear_delete(context)
    await update.message.reply_text(messages.EXPENSE_DELETE_CANCELLED, reply_markup=expense_menu())
    return ConversationHandler.END