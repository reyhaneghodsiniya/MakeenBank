import time
from datetime import datetime, timezone
from telegram import Update
from telegram.ext import TypeHandler
from telegram.request import HTTPXRequest
import logging
import os
import httpx

from dotenv import load_dotenv
from telegram.ext import (
    Application,
    CommandHandler,
    ConversationHandler,
    MessageHandler,
    filters,
)

from main.database.connection import pool
from main.repositories.expenseparticipants_repository import ExpenseParticipantsRepository
from main.repositories.shared_expanse_repository import SharedExpensesRepository
from main.repositories.transaction_repositories import TransactionRepositories
from main.repositories.user_repositories import UserRepositories
from main.robot.handlers.admin_handlers.common import switch_to_admin_menu, switch_to_user_menu
from main.robot.handlers.admin_handlers.active_user import receive_activate_account, start_activate
from main.robot.handlers.admin_handlers.deactive_user import receive_deactivate_account, start_deactivate
from main.robot.handlers.admin_handlers.show_transaction import (
    receive_transaction_id,
    show_all_transactions,
    show_recent_transactions,
    start_search,
)
from main.robot.handlers.admin_handlers.show_users import show_users
from main.robot.handlers.cancel_handler import cancel_handler, logout_handler
from main.robot.handlers.error_handler import error_handler
from main.robot.handlers.login_handler import receive_login_pin
from main.robot.handlers.register_handler import receive_register_email,receive_register_pin
from main.robot.handlers.start_handler import start_handler
from main.robot.handlers.unknown_handler import unknown_handler
from main.robot.handlers.user_handlers.deposit import receive_deposit_amount, start_deposit
from main.robot.handlers.user_handlers.expense import (
    show_expense_credits,
    show_expense_debts,
    start_expense,
)
from main.robot.handlers.user_handlers.expense_create import (
    cancel_expense_new,
    confirm_expense,
    finish_expense_participants,
    receive_expense_account,
    receive_expense_amount,
    receive_expense_own_share,
    remind_expense_confirm,
    start_expense_new,
)

from main.robot.handlers.user_handlers.expense_pay import (
    cancel_expense_pay,
    confirm_expense_pay,
    receive_expense_pay_id,
    remind_expense_pay_confirm,
    start_expense_pay,
)

from main.robot.handlers.user_handlers.expense_manage import (
    cancel_expense_delete,
    confirm_expense_delete,
    receive_expense_delete_id,
    remind_expense_delete_confirm,
    show_my_expenses,
    start_expense_delete,
)
from main.robot.handlers.user_handlers.expense_edit import (
    cancel_expense_edit,
    change_total_no,
    change_total_yes,
    confirm_expense_edit,
    edit_add,
    edit_remove,
    edit_share,
    receive_expense_edit_account,
    receive_expense_edit_amount,
    receive_expense_edit_id,
    receive_expense_edit_total,
    remind_expense_edit_confirm,
    remind_expense_edit_menu,
    remind_expense_edit_total,
    save_expense_edit,
    start_expense_edit,
)

from main.robot.handlers.user_handlers.show_balance import show_balance
from main.robot.handlers.user_handlers.show_profile import show_profile
from main.robot.handlers.user_handlers.transaction_history import (
    start_history,
    show_month_history,
    show_all_user_history,
    start_custom_history,
    receive_history_start_date,
    receive_history_end_date,
    back_to_main_menu,
    start_user_search,
    receive_user_transaction_id,
)
from main.robot.handlers.user_handlers.transfer import (
    receive_transfer_account,
    receive_transfer_amount,
    start_transfer,
)
from main.robot.handlers.user_handlers.withdraw import (
    back_to_withdraw_category,
    receive_withdraw_amount,
    receive_withdraw_category,
    start_withdraw,
)
from main.robot import messages
from main.robot.states import (
    ADMIN_ACTIVATE,
    ADMIN_DEACTIVATE,
    ADMIN_TRANSACTION_ID,
    DEPOSIT_AMOUNT,
    LOGIN_PIN,
    REGISTER_EMAIL,
    REGISTER_PIN,
    TRANSFER_ACCOUNT,
    TRANSFER_AMOUNT,
    WITHDRAW_AMOUNT,
    HISTORY_START_DATE,
    HISTORY_END_DATE,
    USER_TRANSACTION_ID,
    EXPENSE_ACCOUNT,
    EXPENSE_AMOUNT,
    EXPENSE_CONFIRM,
    EXPENSE_OWN_SHARE,
    EXPENSE_PAY_ID,
    EXPENSE_PAY_CONFIRM,
    EXPENSE_DELETE_ID,
    EXPENSE_DELETE_CONFIRM,
    EXPENSE_EDIT_ID,
    EXPENSE_EDIT_ASK_TOTAL,
    EXPENSE_EDIT_TOTAL,
    EXPENSE_EDIT_MENU,
    EXPENSE_EDIT_ACCOUNT,
    EXPENSE_EDIT_AMOUNT,
    EXPENSE_EDIT_CONFIRM,
    WITHDRAW_CATEGORY,

)
from main.service.emailservice import EmailService
from main.robot.handlers.user_handlers.expense_chart import show_expense_chart
from main.service.sharedexpenseservice import ExpenseService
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

async def log_start(update, context):
    message = update.message
    if message:
        lag = (datetime.now(timezone.utc) - message.date).total_seconds()
        context.chat_data["started"] = time.monotonic()
        logger.info("TIMING received after %.1f s", lag)


async def log_end(update, context):
    started = context.chat_data.pop("started", None) if update.message else None
    if started is not None:
        logger.info("TIMING handled in %.1f s", time.monotonic() - started)


def build_application() -> Application:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN not found in .env")

    user_repository = UserRepositories(pool)
    transaction_repository = TransactionRepositories(pool)
    shared_expense_repository = SharedExpensesRepository(pool)
    expense_participant_repository = ExpenseParticipantsRepository(pool)
    # سرویس ایمیل را یک‌بار می‌سازیم و به سرویس‌هایی که ایمیل می‌فرستند می‌دهیم
    email_service = EmailService()

    def ipv4_request():
        # فقط IPv4؛ اگر اتصال برقرار نشد، تا ۳ بار دیگر تلاش می‌شود
        return HTTPXRequest(
            connect_timeout=5,
            read_timeout=30,
            write_timeout=30,
            pool_timeout=30,
            httpx_kwargs={
                "transport": httpx.AsyncHTTPTransport(local_address="0.0.0.0", retries=3)
            },
        )
    application = (
        Application.builder()
        .token(token)
        .request(ipv4_request())
        .get_updates_request(ipv4_request())
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    # سرویس‌ها یک‌بار ساخته می‌شوند و handlerها از bot_data آن‌ها را برمی‌دارند
    user_service = UserService(pool, user_repository, email_service)
    transaction_service = TransactionService(
        pool, user_repository, transaction_repository, email_service
    )
    application.bot_data["user_service"] = user_service
    application.bot_data["transaction_service"] = transaction_service
    # سرویس دنگ از همان transaction_service استفاده می‌کند (برداشت و انتقال پول)
    application.bot_data["expense_service"] = ExpenseService(
        pool,
        shared_expense_repository,
        expense_participant_repository,
        transaction_service,
        user_repository,
        email_service,
    )
    # ربات بانکی فقط در چت خصوصی کار می‌کند، نه در گروه.
    # UpdateType.MESSAGE یعنی پیام‌های «ویرایش‌شده» نادیده گرفته شوند (تا ویرایش مبلغ، عملیات را تکرار نکند)
    private = filters.ChatType.PRIVATE & filters.UpdateType.MESSAGE

    # گفتگوی ورود/ثبت‌نام: /start شروع می‌کند و بعد منتظر PIN می‌ماند.
    # fallbacks: اگر وسط گفتگو دوباره /start زده شد، از اول شروع می‌شود.
    auth_conversation = ConversationHandler(
        entry_points=[CommandHandler("start", start_handler, filters=private)],
        states={
            LOGIN_PIN: [
                MessageHandler(private & filters.TEXT & ~filters.COMMAND, receive_login_pin)
            ],
            REGISTER_EMAIL: [
                MessageHandler(private & filters.TEXT & ~filters.COMMAND, receive_register_email)
            ],
            REGISTER_PIN: [
                MessageHandler(private & filters.TEXT & ~filters.COMMAND, receive_register_pin)
            ],
        },
        fallbacks=[CommandHandler("start", start_handler, filters=private)],
    )
    application.add_handler(auth_conversation)

    # همه دکمه‌های منو در «یک» گفتگو هستند، تا زدن دکمه جدید وسط یک عملیات، آن را عوض کند
    # (نه اینکه متن دکمه به‌جای مبلغ خوانده شود).
    def button(text, callback):
        return MessageHandler(private & filters.Text([text]), callback)

    # پیام متنی‌ای که دستور یا دکمه منو نیست
    typed = private & filters.TEXT & ~filters.COMMAND & ~filters.Text(messages.MENU_BUTTONS)

    states = {
        DEPOSIT_AMOUNT: receive_deposit_amount,
        WITHDRAW_CATEGORY: receive_withdraw_category,
        WITHDRAW_AMOUNT: receive_withdraw_amount,
        TRANSFER_ACCOUNT: receive_transfer_account,
        TRANSFER_AMOUNT: receive_transfer_amount,
        ADMIN_DEACTIVATE: receive_deactivate_account,
        ADMIN_ACTIVATE: receive_activate_account,
        ADMIN_TRANSACTION_ID: receive_transaction_id,
        HISTORY_START_DATE: receive_history_start_date,
        HISTORY_END_DATE: receive_history_end_date,
        USER_TRANSACTION_ID: receive_user_transaction_id,
        EXPENSE_OWN_SHARE: receive_expense_own_share,
        EXPENSE_ACCOUNT: receive_expense_account,
        EXPENSE_AMOUNT: receive_expense_amount,
        EXPENSE_CONFIRM: remind_expense_confirm,
        EXPENSE_PAY_ID: receive_expense_pay_id,
        EXPENSE_PAY_CONFIRM: remind_expense_pay_confirm,
        EXPENSE_DELETE_ID: receive_expense_delete_id,
        EXPENSE_DELETE_CONFIRM: remind_expense_delete_confirm,
        EXPENSE_EDIT_ID: receive_expense_edit_id,
        EXPENSE_EDIT_ASK_TOTAL: remind_expense_edit_total,
        EXPENSE_EDIT_TOTAL: receive_expense_edit_total,
        EXPENSE_EDIT_MENU: remind_expense_edit_menu,
        EXPENSE_EDIT_ACCOUNT: receive_expense_edit_account,
        EXPENSE_EDIT_AMOUNT: receive_expense_edit_amount,
        EXPENSE_EDIT_CONFIRM: remind_expense_edit_confirm,
    
    }
    menu_conversation = ConversationHandler(
        entry_points=[
            button(messages.BUTTON_BALANCE, show_balance),
            button(messages.BUTTON_PROFILE, show_profile),
            button(messages.BUTTON_DEPOSIT, start_deposit),
            button(messages.BUTTON_WITHDRAW, start_withdraw),
            button(messages.BUTTON_TRANSFER, start_transfer),
            button(messages.BUTTON_CHART, show_expense_chart),
            button(messages.BUTTON_BACK_PREVIOUS, back_to_withdraw_category),

            button(messages.BUTTON_HISTORY, start_history),
            button(messages.BUTTON_EXPENSE, start_expense),
            button(messages.BUTTON_EXPENSE_NEW, start_expense_new),
            button(messages.BUTTON_EXPENSE_MINE, show_my_expenses),
            button(messages.BUTTON_EXPENSE_DELETE, start_expense_delete),
            button(messages.BUTTON_EXPENSE_DELETE_CONFIRM, confirm_expense_delete),
            button(messages.BUTTON_EXPENSE_DELETE_CANCEL, cancel_expense_delete),
            button(messages.BUTTON_EXPENSE_EDIT, start_expense_edit),
            button(messages.BUTTON_EXPENSE_EDIT_YES, change_total_yes),
            button(messages.BUTTON_EXPENSE_EDIT_NO, change_total_no),
            button(messages.BUTTON_EXPENSE_EDIT_SHARE, edit_share),
            button(messages.BUTTON_EXPENSE_EDIT_ADD, edit_add),
            button(messages.BUTTON_EXPENSE_EDIT_REMOVE, edit_remove),
            button(messages.BUTTON_EXPENSE_EDIT_SAVE, save_expense_edit),
            button(messages.BUTTON_EXPENSE_EDIT_CONFIRM, confirm_expense_edit),
            button(messages.BUTTON_EXPENSE_EDIT_CANCEL, cancel_expense_edit),
            button(messages.BUTTON_EXPENSE_FINISH, finish_expense_participants),
            button(messages.BUTTON_EXPENSE_CONFIRM, confirm_expense),
            button(messages.BUTTON_EXPENSE_CANCEL, cancel_expense_new),
            button(messages.BUTTON_EXPENSE_DEBTS, show_expense_debts),
            button(messages.BUTTON_EXPENSE_CREDITS, show_expense_credits),
            button(messages.BUTTON_EXPENSE_PAY, start_expense_pay),
            button(messages.BUTTON_EXPENSE_PAY_CONFIRM, confirm_expense_pay),
            button(messages.BUTTON_EXPENSE_PAY_CANCEL, cancel_expense_pay),
            button(messages.BUTTON_HISTORY_MONTH, show_month_history),
            button(messages.BUTTON_HISTORY_CUSTOM, start_custom_history),
            button(messages.BUTTON_HISTORY_ALL, show_all_user_history),
            button(messages.BUTTON_SEARCH_MY_TRANSACTION, start_user_search),
            button(messages.BUTTON_BACK, back_to_main_menu),
            button(messages.BUTTON_LOGOUT, logout_handler),
            button(messages.BUTTON_USERS, show_users),
            button(messages.BUTTON_ALL_TRANSACTIONS, show_all_transactions),
            button(messages.BUTTON_RECENT_TRANSACTIONS, show_recent_transactions),
            button(messages.BUTTON_SEARCH_TRANSACTION, start_search),
            button(messages.BUTTON_SWITCH_USER, switch_to_user_menu),
            button(messages.BUTTON_SWITCH_ADMIN, switch_to_admin_menu),
            button(messages.BUTTON_ACTIVATE, start_activate),
            button(messages.BUTTON_DEACTIVATE, start_deactivate),

            CommandHandler("deposit", start_deposit, filters=private),
            CommandHandler("withdraw", start_withdraw, filters=private),
        ],
        states={state: [MessageHandler(typed, callback)] for state, callback in states.items()},
        fallbacks=[CommandHandler("cancel", cancel_handler, filters=private)],
        allow_reentry=True,
    )
    application.add_handler(menu_conversation)

    # این دو باید آخر باشند: فقط وقتی اجرا می‌شوند که هیچ گفتگویی پیام را نگرفته باشد
    application.add_handler(CommandHandler("cancel", cancel_handler, filters=private))
    application.add_handler(MessageHandler(private & filters.TEXT, unknown_handler))
    application.add_handler(TypeHandler(Update, log_start), group=-1)
    application.add_handler(TypeHandler(Update, log_end), group=1)
    application.add_error_handler(error_handler)
    return application