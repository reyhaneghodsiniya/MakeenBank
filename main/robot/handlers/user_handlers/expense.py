"""منوی دنگ (هزینه مشترک)."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import expense_menu


async def start_expense(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «دنگ»: منوی دنگ را نشان می‌دهد."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    # اگر کاربر وسط عملیات دیگری (مثلاً واریز) بود، آن را رها می‌کنیم
    context.user_data.pop(FLOW_KEY, None)
    await update.message.reply_text(messages.EXPENSE_MENU, reply_markup=expense_menu())
    return ConversationHandler.END