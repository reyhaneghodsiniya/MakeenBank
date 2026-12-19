"""بخش مشترک هندلرهای ادمین: چک دسترسی."""

from telegram import Update
from telegram.ext import ContextTypes

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from telegram.ext import ContextTypes, ConversationHandler
from main.robot.handlers.auth import SESSION_KEY, MENU_VIEW_KEY, check_authentication, current_menu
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

async def switch_to_user_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ادمین به منوی عملیات کاربری می‌رود."""
    if not await check_admin_access(update, context):
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)
    context.user_data[MENU_VIEW_KEY] = "user"
    await update.effective_message.reply_text(
        messages.SWITCHED_TO_USER, reply_markup=current_menu(context)
    )
    return ConversationHandler.END


async def switch_to_admin_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ادمین به منوی مدیریت برمی‌گردد."""
    if not await check_admin_access(update, context):
        return ConversationHandler.END

    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop(MENU_VIEW_KEY, None)
    await update.effective_message.reply_text(
        messages.SWITCHED_TO_ADMIN, reply_markup=current_menu(context)
    )
    return ConversationHandler.END
