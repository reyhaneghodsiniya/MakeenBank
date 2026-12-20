import logging

from telegram import ReplyKeyboardRemove,Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.admin_handlers.common import check_admin_access
from main.robot.handlers.auth import SESSION_KEY
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.states import ADMIN_DEACTIVATE
from main.robot.utils import normalize_number

FLOW_NAME = "deactivate"

logger = logging.getLogger(__name__)


async def force_logout(context: ContextTypes.DEFAULT_TYPE, target):
    """کاربر غیرفعال‌شده را همان لحظه از حسابش خارج می‌کند (بدون اینکه خودش پیامی بدهد)."""
    # ۱) نشست او را پاک می‌کنیم؛ با .clear() همان دیکشنری جایگزین نمی‌شود، پس هندلرها هم می‌بینند
    context.application.user_data[target.telegram_id].clear()

    # ۲) به او خبر می‌دهیم و منوی بانکی را از صفحه‌اش برمی‌داریم
    try:
        await context.bot.send_message(
            chat_id=target.telegram_id,
            text=messages.ACCOUNT_DEACTIVATED_NOW,
            reply_markup=ReplyKeyboardRemove(),
        )
    except TelegramError:
        # مثلاً کاربر ربات را بلاک کرده؛ نشستش پاک شده و همین کافی است
        logger.warning("Could not notify deactivated user %s", target.user_id)


async def start_deactivate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin_access(update, context):
        return ConversationHandler.END
    context.user_data[FLOW_KEY] = FLOW_NAME
    await update.message.reply_text(messages.ASK_DEACTIVATE)
    return ADMIN_DEACTIVATE


async def receive_deactivate_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_admin_access(update, context):
        return ConversationHandler.END

    admin_id = context.user_data[SESSION_KEY]
    user_service = context.bot_data["user_service"]
    target = await user_service.find_by_account_number(admin_id, normalize_number(update.message.text))
    if target is None:
        await update.message.reply_text(messages.USER_NOT_FOUND)
        return ADMIN_DEACTIVATE

    if target.user_id == admin_id:
        await update.message.reply_text(messages.CANNOT_DEACTIVATE_SELF)
        return ADMIN_DEACTIVATE

    try:
        await user_service.deactive_user(admin_id, target.user_id)
    except ValueError:
        await update.message.reply_text(messages.USER_NOT_FOUND)
        return ADMIN_DEACTIVATE
    await force_logout(context, target)   
    context.user_data.pop(FLOW_KEY, None)
    await update.message.reply_text(messages.USER_DEACTIVATED)
    return ConversationHandler.END
