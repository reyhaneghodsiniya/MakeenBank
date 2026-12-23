"""ابزارهای کوچکِ مشترک بین هندلرها."""

import re
from datetime import date, datetime
from decimal import Decimal

from main.robot import messages

# ارقام فارسی و عربی -> انگلیسی، و جداکننده‌های هزارگان/اعشار فارسی
_NORMALIZE = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬،",
    "01234567890123456789.,,",
)

# حداکثر مبلغ مجاز در هر عملیات (ستون دیتابیس NUMERIC(18,2) است؛ این عدد خیلی پایین‌تر از سقف آن است)
MAX_AMOUNT = Decimal("1000000000000")

_AMOUNT_PATTERN = re.compile(r"[0-9]+(\.[0-9]{1,2})?")


def normalize_number(text: str) -> str:
    """ارقام فارسی را انگلیسی می‌کند و فاصله‌ها را برمی‌دارد (برای شماره حساب و شناسه)."""
    return text.strip().translate(_NORMALIZE).replace(" ", "")


def format_transaction(t) -> str:
    kind = messages.TRANSACTION_TYPES.get(t.transaction_type, t.transaction_type)
    if t.transaction_category:
        kind += f" ({messages.WITHDRAW_CATEGORIES.get(t.transaction_category, t.transaction_category)})"
    return f"#{t.transaction_id} | {kind} | {t.amount:,.2f} | {t.created_at:%Y-%m-%d %H:%M}"


async def send_lines(message, title: str, lines: list):
    """پیام‌های طولانی را تکه‌تکه می‌فرستد (سقف تلگرام ۴۰۹۶ کاراکتر است)."""
    chunk = title
    for line in lines:
        if len(chunk) + len(line) > 3900:
            await message.reply_text(chunk)
            chunk = line
        else:
            chunk += "\n" + line
    await message.reply_text(chunk)


def parse_amount(text: str):
    """متن کاربر را به Decimal تبدیل می‌کند؛ اگر مبلغ معتبر نبود None برمی‌گرداند.

    معتبر یعنی: عدد مثبت، حداکثر دو رقم اعشار، و کمتر از MAX_AMOUNT.
    ارقام فارسی و جداکننده هزارگان (مثل 1,500,000) هم پذیرفته می‌شوند.
    """
    cleaned = text.strip().translate(_NORMALIZE).replace(",", "")
    if not _AMOUNT_PATTERN.fullmatch(cleaned):
        return None

    amount = Decimal(cleaned)
    if amount <= 0 or amount > MAX_AMOUNT:
        return None
    return amount

# ایمیل: ستون email در دیتابیس VARCHAR(254) است؛ بخش قبل از @ حداکثر ۶۴ کاراکتر
MAX_EMAIL_LENGTH = 254
MAX_EMAIL_LOCAL_LENGTH = 64
_EMAIL_PATTERN = re.compile(
    r"[a-z0-9._%+-]+@(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}"
)


def parse_email(text: str):
    """متن کاربر را به یک ایمیل استاندارد تبدیل می‌کند؛ اگر نامعتبر بود None برمی‌گرداند.

    ایمیل حروف کوچک می‌شود، تا «Ali@Mail.com» و «ali@mail.com» دو ایمیل متفاوت حساب نشوند
    (ستون email در دیتابیس UNIQUE است).
    """
    email = text.strip().lower()
    if len(email) > MAX_EMAIL_LENGTH or ".." in email:
        return None
    if not _EMAIL_PATTERN.fullmatch(email):
        return None
    local_part = email.split("@")[0]
    if len(local_part) > MAX_EMAIL_LOCAL_LENGTH or local_part.startswith(".") or local_part.endswith("."):
        return None
    return email

MIN_HISTORY_YEAR = 2000
_DATE_PATTERN = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def parse_history_date(text: str):
    """متن کاربر را به date تبدیل می‌کند؛ اگر نامعتبر بود None برمی‌گرداند.

    معتبر یعنی: قالب دقیق YYYY-MM-DD، تاریخ واقعی تقویم،
    سال از MIN_HISTORY_YEAR به بعد، و نه در آینده.
    """
    cleaned = normalize_number(text)
    if not _DATE_PATTERN.fullmatch(cleaned):
        return None
    try:
        parsed = datetime.strptime(cleaned, "%Y-%m-%d").date()
    except ValueError:
        return None
    if parsed.year < MIN_HISTORY_YEAR or parsed > date.today():
        return None
    return parsed
