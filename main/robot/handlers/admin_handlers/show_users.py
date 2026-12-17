from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot.handlers.admin_handlers.common import check_admin_access
from main.robot.handlers.auth import SESSION_KEY
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.utils import send_lines


async def show_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin_access(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)
    users = await context.bot_data["user_service"].show_users(context.user_data[SESSION_KEY])
    # PIN (حتی به‌صورت هش) هرگز نمایش داده نمی‌شود
    lines = [
        f"{u.account_number} | {u.role} | {'فعال' if u.is_active else 'غیرفعال'} | {u.balance:,.2f}"
        for u in sorted(users, key=lambda u: u.user_id)
    ]
    await send_lines(update.message, f"کاربران ({len(users)}):", lines)
    return ConversationHandler.END
