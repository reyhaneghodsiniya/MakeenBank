import logging
import os

from dotenv import load_dotenv
from telegram.ext import Application, CommandHandler, filters

from main.database.connection import pool
from main.repositories.transaction_repositories import TransactionRepositories
from main.repositories.user_repositories import UserRepositories
from main.robot.handlers.error_handler import error_handler
from main.robot.handlers.login_handler import receive_login_pin
from main.robot.handlers.start_handler import start_handler
from main.robot.states import LOGIN_PIN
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
        },
        fallbacks=[CommandHandler("start", start_handler, filters=private)],
    )
    application.add_handler(auth_conversation)

    application.add_error_handler(error_handler)
    return application