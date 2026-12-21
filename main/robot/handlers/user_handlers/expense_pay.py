"""پرداخت سهم دنگ: بدهی‌ها نشان داده می‌شود، کاربر شماره دنگ را می‌دهد، تأیید می‌کند و سهمش به حساب سازنده می‌رود.

انتقال پول و علامت «پرداخت‌شده» در خود سرویس (ExpenseService.participant_paid) و در یک transaction انجام می‌شود؛
اینجا فقط گفتگو با کاربر و تبدیل خطاهای سرویس به پیام است.
"""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication, current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.keyboards.user_menu import expense_menu, expense_pay_cancel_menu, expense_pay_confirm_menu
from main.robot.states import EXPENSE_PAY_CONFIRM, EXPENSE_PAY_ID
from main.robot.utils import normalize_number, send_lines
from main.service.transactionservice import InsufficientBalanceError, ReceiverNotFoundError

FLOW_NAME = "expense_pay"
DEBTS_KEY = "expense_pay_debts"  # {expense_id: (شماره حساب طلبکار, مبلغ)} بدهی‌هایی که نشان داده‌ایم
SELECTED_KEY = "expense_pay_selected"  # بدهی‌ای که کاربر انتخاب کرده


def _clear(context):
    for key in (FLOW_KEY, DEBTS_KEY, SELECTED_KEY):
        context.user_data.pop(key, None)


async def _stale(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه از یک صفحه قدیمی مانده؛ کاربر را به منوی اصلی می‌بریم."""
    _clear(context)
    await update.message.reply_text(messages.BACK_TO_MENU, reply_markup=current_menu(context))
    return ConversationHandler.END


async def start_expense_pay(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «پرداخت سهم»: بدهی‌ها را نشان می‌دهد و شماره دنگ را می‌پرسد."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    rows = await context.bot_data["expense_service"].list_user_debts(context.user_data[SESSION_KEY])
    if not rows:
        _clear(context)
        await update.message.reply_text(messages.EXPENSE_NO_DEBTS, reply_markup=expense_menu())
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    context.user_data.pop(SELECTED_KEY, None)
    context.user_data[DEBTS_KEY] = {expense_id: (account, amount) for expense_id, account, amount, _ in rows}

    lines = [
        messages.EXPENSE_DEBT_LINE.format(
            expense_id=expense_id,
            account_number=account_number,
            amount=f"{amount:,.2f}",
            created_at=f"{created_at:%Y-%m-%d %H:%M}",
        )
        for expense_id, account_number, amount, created_at in rows
    ]
    await send_lines(update.message, messages.EXPENSE_DEBTS_TITLE, lines)
    await update.message.reply_text(messages.ASK_EXPENSE_PAY_ID, reply_markup=expense_pay_cancel_menu())
    return EXPENSE_PAY_ID


async def receive_expense_pay_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حالت EXPENSE_PAY_ID: شماره دنگ را می‌گیرد و خلاصه پرداخت را نشان می‌دهد."""
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    debts = context.user_data.get(DEBTS_KEY) or {}
    raw = normalize_number(update.message.text).lstrip("#")
    # isascii: بعضی نویسه‌ها (مثل ²) isdigit هستند ولی int() آن‌ها را نمی‌پذیرد
    if not (raw.isascii() and raw.isdigit()) or int(raw) not in debts:
        await update.message.reply_text(messages.EXPENSE_PAY_INVALID_ID)
        return EXPENSE_PAY_ID

    expense_id = int(raw)
    account_number, amount = debts[expense_id]
    balance = await context.bot_data["user_service"].show_balance(context.user_data[SESSION_KEY])
    context.user_data[SELECTED_KEY] = {"expense_id": expense_id, "account_number": account_number, "amount": amount}
    await update.message.reply_text(
        messages.EXPENSE_PAY_SUMMARY.format(
            expense_id=expense_id,
            amount=f"{amount:,.2f}",
            account_number=account_number,
            balance=f"{balance:,.2f}",
        ),
        reply_markup=expense_pay_confirm_menu(),
    )
    return EXPENSE_PAY_CONFIRM


async def remind_expense_pay_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """در مرحله تأیید، هر متن دیگری را رد می‌کند و دکمه‌ها را یادآوری می‌کند."""
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    await update.message.reply_text(messages.EXPENSE_PAY_USE_BUTTONS, reply_markup=expense_pay_confirm_menu())
    return EXPENSE_PAY_CONFIRM


async def confirm_expense_pay(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «تأیید و پرداخت»: سهم را از طریق سرویس می‌پردازد."""
    selected = context.user_data.get(SELECTED_KEY)
    if context.user_data.get(FLOW_KEY) != FLOW_NAME or selected is None:
        return await _stale(update, context)
    if not await check_authentication(update, context):
        return ConversationHandler.END

    user_id = context.user_data[SESSION_KEY]
    user_service = context.bot_data["user_service"]
    try:
        await context.bot_data["expense_service"].participant_paid(selected["expense_id"], user_id)
    except InsufficientBalanceError:
        balance = await user_service.show_balance(user_id)
        await update.message.reply_text(
            messages.EXPENSE_PAY_INSUFFICIENT.format(balance=f"{balance:,.2f}", amount=f"{selected['amount']:,.2f}"),
            reply_markup=expense_pay_confirm_menu(),
        )
        return EXPENSE_PAY_CONFIRM
    except ReceiverNotFoundError:
        # حساب سازنده دنگ غیرفعال شده است
        _clear(context)
        await update.message.reply_text(messages.EXPENSE_PAY_CREDITOR_INACTIVE, reply_markup=expense_menu())
        return ConversationHandler.END
    except ValueError:
        # باید بعد از exceptهای بالا بیاید، چون آن‌ها زیرمجموعه ValueError هستند.
        # یعنی این سهم قبلاً پرداخت شده (مثلاً از یک گفتگوی دیگر) یا دنگ حذف شده است
        _clear(context)
        await update.message.reply_text(messages.EXPENSE_PAY_ALREADY, reply_markup=expense_menu())
        return ConversationHandler.END

    _clear(context)
    balance = await user_service.show_balance(user_id)
    await update.message.reply_text(
        messages.EXPENSE_PAID.format(
            expense_id=selected["expense_id"],
            amount=f"{selected['amount']:,.2f}",
            account_number=selected["account_number"],
            balance=f"{balance:,.2f}",
        ),
        reply_markup=expense_menu(),
    )
    return ConversationHandler.END


async def cancel_expense_pay(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «لغو پرداخت»."""
    if not await check_authentication(update, context):
        return ConversationHandler.END

    _clear(context)
    await update.message.reply_text(messages.EXPENSE_PAY_CANCELLED, reply_markup=expense_menu())
    return ConversationHandler.END