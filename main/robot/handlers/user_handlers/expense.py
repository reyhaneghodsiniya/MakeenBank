"""منوی دنگ (هزینه مشترک) و نمایش بدهی‌ها و طلب‌ها."""

from decimal import Decimal

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import expense_menu
from main.robot.utils import send_lines


async def start_expense(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «دنگ»: منوی دنگ را نشان می‌دهد."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    # اگر کاربر وسط عملیات دیگری (مثلاً واریز) بود، آن را رها می‌کنیم
    context.user_data.pop(FLOW_KEY, None)
    await update.message.reply_text(messages.EXPENSE_MENU, reply_markup=expense_menu())
    return ConversationHandler.END


async def _show_rows(update, rows, title, line_template):
    """لیست ردیف‌ها (expense_id, شماره حساب, مبلغ, تاریخ) و جمع کل را می‌فرستد."""
    lines = [
        line_template.format(
            expense_id=expense_id,
            account_number=account_number,
            amount=f"{amount:,.2f}",
            created_at=f"{created_at:%Y-%m-%d %H:%M}",
        )
        for expense_id, account_number, amount, created_at in rows
    ]
    total = sum((row[2] for row in rows), Decimal("0"))
    # send_lines اگر لیست طولانی باشد آن را تکه‌تکه می‌فرستد (سقف تلگرام ۴۰۹۶ کاراکتر)
    await send_lines(update.message, title, lines)
    await update.message.reply_text(
        messages.EXPENSE_LIST_TOTAL.format(total=f"{total:,.2f}"), reply_markup=expense_menu()
    )


async def show_expense_debts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «بدهی‌های من»: دنگ‌هایی که سهمشان را هنوز نپرداخته‌ام."""
    if not await check_authentication(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)

    rows = await context.bot_data["expense_service"].list_user_debts(context.user_data[SESSION_KEY])
    if not rows:
        await update.message.reply_text(messages.EXPENSE_NO_DEBTS, reply_markup=expense_menu())
        return ConversationHandler.END

    await _show_rows(update, rows, messages.EXPENSE_DEBTS_TITLE, messages.EXPENSE_DEBT_LINE)
    return ConversationHandler.END


async def show_expense_credits(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «طلب‌های من»: سهم‌هایی که دیگران هنوز به من نپرداخته‌اند."""
    if not await check_authentication(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)

    rows = await context.bot_data["expense_service"].list_user_credits(context.user_data[SESSION_KEY])
    if not rows:
        await update.message.reply_text(messages.EXPENSE_NO_CREDITS, reply_markup=expense_menu())
        return ConversationHandler.END

    await _show_rows(update, rows, messages.EXPENSE_CREDITS_TITLE, messages.EXPENSE_CREDIT_LINE)
    return ConversationHandler.END