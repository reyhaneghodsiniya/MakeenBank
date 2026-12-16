import logging
import os

from dotenv import load_dotenv
from telegram.ext import (
    Application,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
)

from main.database.connection import pool
from main.repositories.transaction_repositories import TransactionRepositories
from main.repositories.user_repositories import UserRepositories
from main.robot.handlers.cancel_handler import cancel_handler
from main.robot.handlers.error_handler import error_handler
from main.robot.handlers.login_handler import receive_login_pin
from main.robot.handlers.register_handler import receive_register_pin
from main.robot.handlers.start_handler import start_handler
from main.robot.handlers.user_handlers.deposit import receive_deposit_amount, start_deposit
from main.robot.handlers.user_handlers.show_balance import show_balance
from main.robot.handlers.user_handlers.withdraw import receive_withdraw_amount, start_withdraw
from main.robot import messages
from main.robot.states import DEPOSIT_AMOUNT, LOGIN_PIN, REGISTER_PIN, WITHDRAW_AMOUNT
from main.service.transactionservice import TransactionService
from main.service.usersevice import UserService

load_dotenv()

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
# کتابخانه httpx در سطح INFO آدرس درخواست‌ها را لاگ می‌کند و آدرس شامل توکن ربات است
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


async def post_init(application: Application):
    """قبل از شروع دریافت پیام‌ها اجرا می‌شود: اتصال‌های دیتابیس را باز می‌کنیم."""
    await pool.open(wait=True, timeout=10)
    logger.info("Database pool opened")


async def post_shutdown(application: Application):
    """هنگام خاموش شدن ربات اجرا می‌شود: اتصال‌ها را می‌بندیم."""
    await pool.close()
    logger.info("Database pool closed")


def build_application() -> Application:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN not found in .env")

    user_repository = UserRepositories(pool)
    transaction_repository = TransactionRepositories(pool)

    application = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    # سرویس‌ها یک‌بار ساخته می‌شوند و handlerها از bot_data آن‌ها را برمی‌دارند
    application.bot_data["user_service"] = UserService(pool, user_repository)
    application.bot_data["transaction_service"] = TransactionService(
        pool, user_repository, transaction_repository
    )

    # ربات بانکی فقط در چت خصوصی کار می‌کند، نه در گروه
    private = filters.ChatType.PRIVATE

    # گفتگوی ورود: /start شروع می‌کند و بعد منتظر PIN می‌ماند.
    # fallbacks: اگر وسط گفتگو دوباره /start زده شد، از اول شروع می‌شود.
    auth_conversation = ConversationHandler(
        entry_points=[CommandHandler("start", start_handler, filters=private)],
        states={
            LOGIN_PIN: [
                MessageHandler(private & filters.TEXT & ~filters.COMMAND, receive_login_pin)
            ],
            REGISTER_PIN: [
                MessageHandler(private & filters.TEXT & ~filters.COMMAND, receive_register_pin)
            ],
        },
        fallbacks=[CommandHandler("start", start_handler, filters=private)],
    )
    application.add_handler(auth_conversation)

    # گفتگوی واریز. ورودی دوم (/deposit) برای تست است تا منتظر دکمه کیبورد نمانیم.
    deposit_conversation = ConversationHandler(
        entry_points=[
            MessageHandler(private & filters.Regex(f"^{messages.BUTTON_DEPOSIT}$"), start_deposit),
            CommandHandler("deposit", start_deposit, filters=private),
        ],
        states={
            DEPOSIT_AMOUNT: [
                MessageHandler(private & filters.TEXT & ~filters.COMMAND, receive_deposit_amount)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_handler, filters=private)],
    )
    application.add_handler(deposit_conversation)

    # گفتگوی برداشت (مثل واریز؛ /withdraw برای تست)
    withdraw_conversation = ConversationHandler(
        entry_points=[
            MessageHandler(private & filters.Regex(f"^{messages.BUTTON_WITHDRAW}$"), start_withdraw),
            CommandHandler("withdraw", start_withdraw, filters=private),
        ],
        states={
            WITHDRAW_AMOUNT: [
                MessageHandler(private & filters.TEXT & ~filters.COMMAND, receive_withdraw_amount)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_handler, filters=private)],
    )
    application.add_handler(withdraw_conversation)

    # دکمه‌های منوی کاربر: وقتی کاربر روی دکمه می‌زند، تلگرام متن دکمه را به‌صورت پیام می‌فرستد
    application.add_handler(
        MessageHandler(
            private & filters.Regex(f"^{messages.BUTTON_BALANCE}$"), show_balance
        )
    )

    application.add_error_handler(error_handler)
    return application