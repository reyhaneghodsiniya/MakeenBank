"""مشاهده پروفایل: شماره حساب، ایمیل، موجودی و تاریخ ساخت حساب (PIN هرگز نمایش داده نمی‌شود)."""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import profile_menu


async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # نگهبان: اگر وارد نشده یا حسابش غیرفعال است، خودش پیام می‌دهد و ما برمی‌گردیم
    if not await check_authentication(update, context):
        return ConversationHandler.END
    context.user_data.pop(FLOW_KEY, None)

    user_service = context.bot_data["user_service"]
    rows = await user_service.show_profile(context.user_data[SESSION_KEY])

    if not rows:
        await update.message.reply_text(messages.GENERIC_ERROR)
        return ConversationHandler.END

    # ترتیب ستون‌ها همان ترتیب get_profile در user_repositories است
    account_number, balance, created_at, email = rows[0]

    await update.message.reply_text(
        messages.PROFILE.format(
            account_number=account_number,
            email=email or messages.EMAIL_NOT_SET,
            balance=f"{balance:,.2f}",
            created_at=f"{created_at:%Y-%m-%d %H:%M}",
        ),
        reply_markup=profile_menu(has_email=bool(email)),
    )
    return ConversationHandler.END