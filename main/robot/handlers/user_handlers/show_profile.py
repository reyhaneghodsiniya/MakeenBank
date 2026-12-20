"""مشاهده پروفایل: شماره حساب، موجودی و تاریخ ساخت حساب (PIN هرگز نمایش داده نمی‌شود)."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication, current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY


async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # نگهبان: اگر وارد نشده یا حسابش غیرفعال است، خودش پیام می‌دهد و ما برمی‌گردیم
    if not await check_authentication(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)

    user_service = context.bot_data["user_service"]
    profile = await user_service.show_profile(context.user_data[SESSION_KEY])

    if profile is None:
        await update.message.reply_text(messages.GENERIC_ERROR)
        return ConversationHandler.END

    await update.message.reply_text(
        messages.PROFILE.format(
            account_number=profile["account_number"],
            balance=f"{profile['balance']:,.2f}",
            created_at=f"{profile['created_at']:%Y-%m-%d %H:%M}",
        ),
         reply_markup=current_menu(context),
    )
    return ConversationHandler.END