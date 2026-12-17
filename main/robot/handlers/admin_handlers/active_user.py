from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.admin_handlers.common import check_admin_access
from main.robot.handlers.auth import SESSION_KEY
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.states import ADMIN_ACTIVATE
from main.robot.utils import normalize_number

FLOW_NAME = "activate"


async def start_activate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin_access(update, context):
        return ConversationHandler.END
    context.user_data[FLOW_KEY] = FLOW_NAME
    await update.message.reply_text(messages.ASK_ACTIVATE)
    return ADMIN_ACTIVATE


async def receive_activate_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_admin_access(update, context):
        return ConversationHandler.END

    admin_id = context.user_data[SESSION_KEY]
    user_service = context.bot_data["user_service"]
    target = await user_service.find_by_account_number(admin_id, normalize_number(update.message.text))
    if target is None:
        await update.message.reply_text(messages.USER_NOT_FOUND)
        return ADMIN_ACTIVATE

    try:
        await user_service.active_user(admin_id, target.user_id)
    except ValueError:
        await update.message.reply_text(messages.USER_NOT_FOUND)
        return ADMIN_ACTIVATE
    context.user_data.pop(FLOW_KEY, None)
    await update.message.reply_text(messages.USER_ACTIVATED)
    return ConversationHandler.END
