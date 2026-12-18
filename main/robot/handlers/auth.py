"""نگهبان ورود: قبل از هر عملیات بانکی چک می‌کند کاربر وارد حساب شده باشد.

نشست (session) کاربر در context.user_data نگه داشته می‌شود:
    context.user_data["user_id"]  ->  بعد از ورود موفق (login_handler) مقدار می‌گیرد
"""

from telegram import Update
from telegram.ext import ContextTypes

from main.robot import messages
from main.robot.keyboards.admin_menu import admin_menu
from main.robot.keyboards.user_menu import user_menu

SESSION_KEY = "user_id"
MENU_VIEW_KEY = "menu_view"   # فقط برای ادمین: "user" یعنی منوی کاربری را می‌بیند


async def check_authentication(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """اگر کاربر وارد شده و حسابش فعال است True برمی‌گرداند، وگرنه پیام می‌دهد و False."""

    # ۱) اصلاً وارد شده؟
    session_user_id = context.user_data.get(SESSION_KEY)
    if session_user_id is None:
        await update.effective_message.reply_text(messages.LOGIN_REQUIRED)
        return False

    # ۲) هنوز هم حسابش فعال است؟ (ممکن است ادمین وسط نشست غیرفعالش کرده باشد)
    user_service = context.bot_data["user_service"]
    user, status = await user_service.check_user_for_login(update.effective_user.id)

    if status == "inactive":
        context.user_data.clear()
        await update.effective_message.reply_text(messages.ACCOUNT_INACTIVE)
        return False

    if status != "login" or user.user_id != session_user_id:
        context.user_data.clear()
        await update.effective_message.reply_text(messages.LOGIN_REQUIRED)
        return False

    return True


def current_menu(context: ContextTypes.DEFAULT_TYPE):
    """کیبورد مناسب نقش کاربر واردشده (و برای ادمین، منویی که انتخاب کرده)."""
    if context.user_data.get("role") != "admin":
        return user_menu()
    if context.user_data.get(MENU_VIEW_KEY) == "user":
        return user_menu(with_admin_switch=True)
    return admin_menu()