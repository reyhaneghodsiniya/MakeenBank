"""ابزارهای کوچکِ مشترک بین هندلرها."""

import re
from decimal import Decimal

# ارقام فارسی و عربی -> انگلیسی، و جداکننده‌های هزارگان/اعشار فارسی
_NORMALIZE = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٬،",
    "01234567890123456789.,,",
)

# حداکثر مبلغ مجاز در هر عملیات (ستون دیتابیس NUMERIC(18,2) است؛ این عدد خیلی پایین‌تر از سقف آن است)
MAX_AMOUNT = Decimal("1000000000000")

_AMOUNT_PATTERN = re.compile(r"[0-9]+(\.[0-9]{1,2})?")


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