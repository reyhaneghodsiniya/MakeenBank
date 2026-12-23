"""نمودار برداشت‌های یک ماه اخیر، به تفکیک دسته‌بندی."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY


async def show_expense_chart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_authentication(update, context):
        return ConversationHandler.END
    # اگر عملیات نیمه‌کاره‌ای (مثل برداشت) باز بود، کنار گذاشته می‌شود
    context.user_data.pop(FLOW_KEY, None)

    user_id = context.user_data[SESSION_KEY]
    # سرویس یک عکس PNG در حافظه برمی‌گرداند، یا اگر هزینه‌ای نبود None
    chart = await context.bot_data["transaction_service"].show_user_expense_chart(user_id)

    if chart is None:
        await update.message.reply_text(messages.NO_EXPENSES_FOR_CHART)
    else:
        await update.message.reply_photo(photo=chart, caption=messages.EXPENSE_CHART_CAPTION)
    return ConversationHandler.END