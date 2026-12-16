from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY


async def show_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # نگهبان: اگر وارد نشده یا حسابش غیرفعال است، خودش پیام می‌دهد و ما برمی‌گردیم
    if not await check_authentication(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)

    user_service = context.bot_data["user_service"]
    user_id = context.user_data[SESSION_KEY]

    balance = await user_service.show_balance(user_id)

    await update.message.reply_text(messages.BALANCE.format(balance=f"{balance:,.2f}"))
    return ConversationHandler.END
