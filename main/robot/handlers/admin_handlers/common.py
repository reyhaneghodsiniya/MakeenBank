"""بخش مشترک هندلرهای ادمین: چک دسترسی."""

from telegram import Update
from telegram.ext import ContextTypes

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY


async def check_admin_access(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    if not await check_authentication(update, context):
        return False
    try:
        await context.bot_data["user_service"].check_admin(context.user_data[SESSION_KEY])
    except PermissionError:
        context.user_data.pop(FLOW_KEY, None)
        await update.effective_message.reply_text(messages.ACCESS_DENIED)
        return False
    return True
