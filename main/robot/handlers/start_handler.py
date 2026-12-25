from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.keyboards.user_menu import email_menu
from main.robot.states import LOGIN_PIN, REGISTER_EMAIL


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """نقطه شروع گفتگو: خودش تشخیص می‌دهد کاربر باید وارد شود یا ثبت‌نام کند."""
    user_service = context.bot_data["user_service"]
    telegram_id = update.effective_user.id

    # هر /start یک شروع تازه است؛ نشست و شمارنده تلاش‌های قبلی پاک می‌شود
    context.user_data.clear()

    _, status = await user_service.check_user_for_login(telegram_id)

    await update.message.reply_text(messages.WELCOME)

    if status == "login":
        await update.message.reply_text(messages.ASK_PIN)
        return LOGIN_PIN

    if status == "inactive":
        await update.message.reply_text(messages.ACCOUNT_INACTIVE)
        return ConversationHandler.END

       # status == "register": ثبت‌نام از ایمیل شروع می‌شود، بعد PIN
    await update.message.reply_text(messages.NOT_REGISTERED)
    await update.message.reply_text(messages.ASK_EMAIL, reply_markup=email_menu())
    return REGISTER_EMAIL