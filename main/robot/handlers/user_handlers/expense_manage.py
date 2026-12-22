"""دنگ‌هایی که خود کاربر ساخته است: مشاهده (و در قدم‌های بعد حذف و ویرایش)."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import expense_menu
from main.robot.utils import send_lines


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


async def show_my_expenses(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «دنگ‌های من»."""
    if not await check_authentication(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)
    user_id = context.user_data[SESSION_KEY]

    # سرویس همه دنگ‌هایی را می‌دهد که کاربر در آن‌ها حضور دارد؛ فقط ساخته‌های خودش را نگه می‌داریم
    expenses = await context.bot_data["expense_service"].show_user_expense_id(user_id)
    mine = sorted((e for e in expenses if e.creator_id == user_id), key=lambda e: e.expense_id, reverse=True)
    if not mine:
        await update.message.reply_text(messages.MY_EXPENSES_EMPTY, reply_markup=expense_menu())
        return ConversationHandler.END

    lines = []
    for expense in mine:
        lines.extend(await _expense_lines(context, expense, user_id))
    await send_lines(update.message, messages.MY_EXPENSES_TITLE, lines)
    return ConversationHandler.END