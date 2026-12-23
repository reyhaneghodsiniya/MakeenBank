"""ویرایش دنگ: انتخاب دنگ، تغییر یا عدم تغییر مبلغ کل، ویرایش شرکت‌کننده‌ها، تأیید.

تغییرها تا لحظه تأیید فقط در پیش‌نویس (context.user_data[DRAFT_KEY]) هستند.
موقع تأیید، تفاوت پیش‌نویس با دنگ اصلی به ExpenseService.update_expense داده می‌شود.
"""

from decimal import Decimal

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler

from main.robot import messages
from main.robot.handlers.auth import SESSION_KEY, check_authentication, current_menu
from main.robot.handlers.cancel_handler import FLOW_KEY
from main.robot.handlers.user_handlers.expense_create import MAX_PARTICIPANTS
from main.robot.handlers.user_handlers.expense_manage import _account_number, _my_expenses, _send_expenses
from main.robot.keyboards.user_menu import (
    expense_edit_cancel_menu,
    expense_edit_confirm_menu,
    expense_edit_menu,
    expense_edit_total_menu,
    expense_menu,
)
from main.robot.states import (
    EXPENSE_EDIT_ACCOUNT,
    EXPENSE_EDIT_AMOUNT,
    EXPENSE_EDIT_ASK_TOTAL,
    EXPENSE_EDIT_CONFIRM,
    EXPENSE_EDIT_ID,
    EXPENSE_EDIT_MENU,
    EXPENSE_EDIT_TOTAL,
)
from main.robot.utils import normalize_number, parse_amount
from main.service.transactionservice import InsufficientBalanceError, ReceiverNotFoundError, SelfTransferError

FLOW_NAME = "expense_edit"
DRAFT_KEY = "expense_edit_draft"


def _clear(context):
    context.user_data.pop(FLOW_KEY, None)
    context.user_data.pop(DRAFT_KEY, None)


def _draft(context):
    """پیش‌نویس ویرایش، یا None اگر این گفتگو فعال نیست."""
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return None
    return context.user_data.get(DRAFT_KEY)


async def _stale(update, context):
    """دکمه از یک صفحه قدیمی مانده."""
    _clear(context)
    await update.message.reply_text(messages.BACK_TO_MENU, reply_markup=current_menu(context))
    return ConversationHandler.END


async def _show_draft(update, context):
    """وضعیت فعلی پیش‌نویس و دکمه‌های ویرایش."""
    draft = context.user_data[DRAFT_KEY]
    draft["action"] = draft["target"] = None
    user_id = context.user_data[SESSION_KEY]
    lines = []
    for uid, person in draft["people"].items():
        who = f"{messages.EXPENSE_YOU} ({person['account']})" if uid == user_id else person["account"]
        lines.append(f"• {who}: {person['amount']:,.2f}")
    shares = sum((p["amount"] for p in draft["people"].values()), Decimal("0"))
    rest = draft["total"] - shares
    if rest > 0:
        status = messages.EXPENSE_EDIT_REMAINING.format(amount=f"{rest:,.2f}")
    elif rest < 0:
        status = messages.EXPENSE_EDIT_OVER.format(amount=f"{-rest:,.2f}")
    else:
        status = messages.EXPENSE_EDIT_BALANCED
    await update.message.reply_text(
        messages.EXPENSE_EDIT_STATE.format(
            expense_id=draft["expense_id"],
            total=f"{draft['total']:,.2f}",
            lines="\n".join(lines),
            status=status,
        ),
        reply_markup=expense_edit_menu(),
    )
    return EXPENSE_EDIT_MENU


async def start_expense_edit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «ویرایش دنگ»."""
    if not await check_authentication(update, context):
        return ConversationHandler.END
    _clear(context)
    user_id = context.user_data[SESSION_KEY]

    mine = await _my_expenses(context, user_id)
    if not mine:
        await update.message.reply_text(messages.MY_EXPENSES_EMPTY, reply_markup=expense_menu())
        return ConversationHandler.END

    context.user_data[FLOW_KEY] = FLOW_NAME
    await _send_expenses(update, context, mine, user_id)
    await update.message.reply_text(messages.ASK_EXPENSE_EDIT_ID, reply_markup=expense_edit_cancel_menu())
    return EXPENSE_EDIT_ID


async def receive_expense_edit_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get(FLOW_KEY) != FLOW_NAME:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END
    user_id = context.user_data[SESSION_KEY]

    raw = normalize_number(update.message.text).lstrip("#")
    mine = {e.expense_id: e for e in await _my_expenses(context, user_id)}
    if not (raw.isascii() and raw.isdigit()) or int(raw) not in mine:
        await update.message.reply_text(messages.EXPENSE_DELETE_INVALID_ID)
        return EXPENSE_EDIT_ID

    expense = mine[int(raw)]
    participants = await context.bot_data["expense_service"].show_participants_expense(user_id, expense.expense_id)
    if any(p.is_paid and p.user_id != user_id for p in participants):
        await update.message.reply_text(messages.EXPENSE_EDIT_HAS_PAID)
        return EXPENSE_EDIT_ID

    people = {}
    for p in participants:
        people[p.user_id] = {"account": await _account_number(context, p.user_id), "amount": p.amount}
    context.user_data[DRAFT_KEY] = {
        "expense_id": expense.expense_id,
        "old_total": expense.total_amount,
        "total": expense.total_amount,
        "old": {uid: person["amount"] for uid, person in people.items()},
        "people": people,
        "action": None,
        "target": None,
    }
    await update.message.reply_text(
        messages.ASK_EXPENSE_EDIT_CHANGE_TOTAL.format(total=f"{expense.total_amount:,.2f}"),
        reply_markup=expense_edit_total_menu(),
    )
    return EXPENSE_EDIT_ASK_TOTAL


async def remind_expense_edit_total(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if _draft(context) is None:
        return ConversationHandler.END
    await update.message.reply_text(messages.EXPENSE_EDIT_USE_BUTTONS, reply_markup=expense_edit_total_menu())
    return EXPENSE_EDIT_ASK_TOTAL


async def change_total_yes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if _draft(context) is None:
        return await _stale(update, context)
    if not await check_authentication(update, context):
        return ConversationHandler.END
    await update.message.reply_text(messages.ASK_EXPENSE_EDIT_TOTAL, reply_markup=expense_edit_cancel_menu())
    return EXPENSE_EDIT_TOTAL


async def change_total_no(update: Update, context: ContextTypes.DEFAULT_TYPE):
    draft = _draft(context)
    if draft is None:
        return await _stale(update, context)
    if not await check_authentication(update, context):
        return ConversationHandler.END
    draft["total"] = draft["old_total"]
    return await _show_draft(update, context)


async def receive_expense_edit_total(update: Update, context: ContextTypes.DEFAULT_TYPE):
    draft = _draft(context)
    if draft is None:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END
    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return EXPENSE_EDIT_TOTAL
    draft["total"] = amount
    return await _show_draft(update, context)


async def _ask_account(update, context, action, question):
    """سه دکمه تغییر سهم، افزودن و حذف: اول شماره حساب را می‌پرسند."""
    draft = _draft(context)
    if draft is None or "people" not in draft:
        return await _stale(update, context)
    if not await check_authentication(update, context):
        return ConversationHandler.END
    draft["action"], draft["target"] = action, None
    await update.message.reply_text(question, reply_markup=expense_edit_cancel_menu())
    return EXPENSE_EDIT_ACCOUNT


async def edit_share(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return await _ask_account(update, context, "share", messages.ASK_EXPENSE_EDIT_SHARE_ACCOUNT)


async def edit_add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return await _ask_account(update, context, "add", messages.ASK_EXPENSE_EDIT_ADD_ACCOUNT)


async def edit_remove(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return await _ask_account(update, context, "remove", messages.ASK_EXPENSE_EDIT_REMOVE_ACCOUNT)


async def receive_expense_edit_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    draft = _draft(context)
    if draft is None:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END

    user_id = context.user_data[SESSION_KEY]
    account = normalize_number(update.message.text)
    people = draft["people"]
    found = next((uid for uid, p in people.items() if p["account"] == account), None)

    if draft["action"] == "add":
        if found is not None:
            await update.message.reply_text(messages.EXPENSE_ALREADY_ADDED)
            return EXPENSE_EDIT_ACCOUNT
        if len(people) >= MAX_PARTICIPANTS:
            await update.message.reply_text(messages.EXPENSE_EDIT_FULL.format(max=MAX_PARTICIPANTS))
            return await _show_draft(update, context)
        try:
            receiver = await context.bot_data["transaction_service"].find_receiver(user_id, account)
        except ReceiverNotFoundError:
            await update.message.reply_text(messages.EXPENSE_ACCOUNT_NOT_FOUND)
            return EXPENSE_EDIT_ACCOUNT
        except SelfTransferError:
            await update.message.reply_text(messages.EXPENSE_SELF_ACCOUNT)
            return EXPENSE_EDIT_ACCOUNT
        draft["target"] = (receiver.user_id, account)
    else:
        if found is None:
            await update.message.reply_text(messages.EXPENSE_EDIT_NOT_IN)
            return EXPENSE_EDIT_ACCOUNT
        if draft["action"] == "remove":
            if found == user_id:
                await update.message.reply_text(messages.EXPENSE_EDIT_CANNOT_REMOVE_SELF)
                return EXPENSE_EDIT_ACCOUNT
            del people[found]
            return await _show_draft(update, context)
        draft["target"] = (found, account)

    await update.message.reply_text(
        messages.ASK_EXPENSE_AMOUNT.format(account_number=account), reply_markup=expense_edit_cancel_menu()
    )
    return EXPENSE_EDIT_AMOUNT


async def receive_expense_edit_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    draft = _draft(context)
    if draft is None or draft.get("target") is None:
        return ConversationHandler.END
    if not await check_authentication(update, context):
        return ConversationHandler.END
    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(messages.INVALID_AMOUNT)
        return EXPENSE_EDIT_AMOUNT
    uid, account = draft["target"]
    draft["people"][uid] = {"account": account, "amount": amount}
    return await _show_draft(update, context)


async def remind_expense_edit_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if _draft(context) is None:
        return ConversationHandler.END
    await update.message.reply_text(messages.EXPENSE_EDIT_USE_BUTTONS, reply_markup=expense_edit_menu())
    return EXPENSE_EDIT_MENU


def build_update(draft):
    """تفاوت پیش‌نویس با دنگ اصلی، به فرمت ExpenseService.update_expense."""
    old, new = draft["old"], {uid: p["amount"] for uid, p in draft["people"].items()}
    update = {}
    if draft["total"] != draft["old_total"]:
        update["total_amount"] = draft["total"]
    added = [{uid: amount} for uid, amount in new.items() if uid not in old]
    removed = [uid for uid in old if uid not in new]
    changed = [{uid: amount} for uid, amount in new.items() if uid in old and amount != old[uid]]
    for key, value in (("add_user", added), ("remove_user", removed), ("update_users", changed)):
        if value:
            update[key] = value
    return update


async def save_expense_edit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «ذخیره تغییرات»: اعتبارسنجی و درخواست تأیید."""
    draft = _draft(context)
    if draft is None or "people" not in draft:
        return await _stale(update, context)
    if not await check_authentication(update, context):
        return ConversationHandler.END

    shares = sum((p["amount"] for p in draft["people"].values()), Decimal("0"))
    if len(draft["people"]) < 2:
        await update.message.reply_text(messages.EXPENSE_EDIT_NEED_PARTICIPANT)
        return await _show_draft(update, context)
    if shares != draft["total"]:
        await update.message.reply_text(messages.EXPENSE_EDIT_MISMATCH)
        return await _show_draft(update, context)
    if not build_update(draft):
        await update.message.reply_text(messages.EXPENSE_EDIT_NO_CHANGE)
        return await _show_draft(update, context)

    diff = draft["total"] - draft["old_total"]
    if diff > 0:
        money = messages.EXPENSE_EDIT_WILL_WITHDRAW.format(amount=f"{diff:,.2f}")
    elif diff < 0:
        money = messages.EXPENSE_EDIT_WILL_DEPOSIT.format(amount=f"{-diff:,.2f}")
    else:
        money = messages.EXPENSE_EDIT_NO_MONEY
    draft["action"] = "confirm"
    await update.message.reply_text(
        messages.EXPENSE_EDIT_SUMMARY.format(money=money), reply_markup=expense_edit_confirm_menu()
    )
    return EXPENSE_EDIT_CONFIRM


async def remind_expense_edit_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if _draft(context) is None:
        return ConversationHandler.END
    await update.message.reply_text(messages.EXPENSE_EDIT_USE_BUTTONS, reply_markup=expense_edit_confirm_menu())
    return EXPENSE_EDIT_CONFIRM


async def confirm_expense_edit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «تأیید ویرایش»."""
    draft = _draft(context)
    if draft is None or draft.get("action") != "confirm":
        return await _stale(update, context)
    if not await check_authentication(update, context):
        return ConversationHandler.END

    user_id = context.user_data[SESSION_KEY]
    try:
        await context.bot_data["expense_service"].update_expense(user_id, draft["expense_id"], build_update(draft))
    except InsufficientBalanceError:
        await update.message.reply_text(messages.EXPENSE_EDIT_INSUFFICIENT)
        return await _show_draft(update, context)
    except ValueError:
        # در این فاصله کسی سهمش را پرداخته یا دنگ حذف شده است
        _clear(context)
        await update.message.reply_text(messages.EXPENSE_EDIT_FAILED, reply_markup=expense_menu())
        return ConversationHandler.END

    _clear(context)
    balance = await context.bot_data["user_service"].show_balance(user_id)
    await update.message.reply_text(
        messages.EXPENSE_EDITED.format(expense_id=draft["expense_id"], balance=f"{balance:,.2f}"),
        reply_markup=expense_menu(),
    )
    return ConversationHandler.END


async def cancel_expense_edit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دکمه «انصراف از ویرایش»."""
    if not await check_authentication(update, context):
        return ConversationHandler.END
    _clear(context)
    await update.message.reply_text(messages.EXPENSE_EDIT_CANCELLED, reply_markup=expense_menu())
    return ConversationHandler.END