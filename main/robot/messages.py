"""همه متن‌هایی که ربات به کاربر نشان می‌دهد، یک‌جا."""

WELCOME = "به MakeenBank خوش آمدید 🏦"

NOT_REGISTERED = "شما هنوز حساب ندارید. برای ساخت حساب، اول ایمیل و بعد یک PIN ده‌رقمی لازم است."
ASK_EMAIL = "ایمیل خود را وارد کنید (اعلان تراکنش‌ها و دنگ‌ها به این ایمیل ارسال می‌شود)."
INVALID_EMAIL = "ایمیل نامعتبر است. یک ایمیل درست، مثل name@example.com، وارد کنید."
EMAIL_ALREADY_USED = "این ایمیل قبلاً برای حساب دیگری ثبت شده است. ایمیل دیگری وارد کنید."
ASK_REGISTER_PIN = "ایمیل ثبت شد ✅\nحالا یک PIN ده‌رقمی عددی انتخاب و ارسال کنید."
REGISTER_EMAIL_LOST = "اطلاعات ثبت‌نام شما از بین رفته است. دوباره ایمیل خود را وارد کنید."
ALREADY_REGISTERED = "این حساب قبلاً ثبت‌نام شده است. برای ورود /start را بزنید."
ACCOUNT_INACTIVE = "حساب شما غیرفعال است. لطفاً با پشتیبانی تماس بگیرید."
ACCOUNT_DEACTIVATED_NOW = "حساب شما توسط مدیر غیرفعال شد و از حساب خارج شدید. برای اطلاعات بیشتر با پشتیبانی تماس بگیرید."
ASK_PIN = "برای ورود، PIN خود را وارد کنید."
LOGIN_REQUIRED = "ابتدا وارد حساب خود شوید. برای شروع /start را بزنید."
LOGIN_SUCCESS = "ورود موفق بود ✅"
INVALID_PIN_FORMAT = "PIN باید دقیقاً ۱۰ رقم عددی باشد. دوباره وارد کنید."
WRONG_PIN = "PIN اشتباه است. {remaining} بار دیگر می‌توانید تلاش کنید."
TOO_MANY_ATTEMPTS = "تعداد تلاش‌های ناموفق زیاد بود. برای شروع دوباره /start را بزنید."

BALANCE = "موجودی شما: {balance}"

ASK_DEPOSIT_AMOUNT = "مبلغ واریز را وارد کنید (فقط عدد، حداکثر دو رقم اعشار).\nبرای لغو /cancel را بزنید."
INVALID_AMOUNT = "مبلغ نامعتبر است. یک عدد مثبت وارد کنید، یا برای لغو /cancel را بزنید."
DEPOSIT_SUCCESS = "واریز انجام شد ✅\nموجودی جدید: {balance}"
ASK_WITHDRAW_AMOUNT = "مبلغ برداشت را وارد کنید (فقط عدد، حداکثر دو رقم اعشار).\nبرای لغو /cancel را بزنید."
INSUFFICIENT_BALANCE = "موجودی کافی نیست. موجودی شما: {balance}\nمبلغ کمتری وارد کنید یا /cancel را بزنید."
WITHDRAW_SUCCESS = "برداشت انجام شد ✅\nموجودی جدید: {balance}"
CANCELLED = "عملیات لغو شد."

ASK_TRANSFER_ACCOUNT = "شماره حساب مقصد را وارد کنید.\nبرای لغو /cancel را بزنید."
RECEIVER_NOT_FOUND = "حساب مقصد پیدا نشد یا غیرفعال است. دوباره وارد کنید یا /cancel را بزنید."
SELF_TRANSFER = "انتقال به حساب خودتان ممکن نیست. شماره حساب دیگری وارد کنید یا /cancel را بزنید."
ASK_TRANSFER_AMOUNT = "مبلغ انتقال را وارد کنید.\nبرای لغو /cancel را بزنید."
TRANSFER_SUCCESS = "انتقال انجام شد ✅\nموجودی جدید: {balance}"

ASK_PAYMENT_CATEGORY = "نوع پرداخت را انتخاب کنید. برای لغو /cancel را بزنید."
INVALID_CATEGORY = "لطفاً یکی از گزینه‌های کیبورد را انتخاب کنید یا /cancel را بزنید."
ASK_PAYMENT_AMOUNT = "مبلغ پرداخت را وارد کنید.\nبرای لغو /cancel را بزنید."
PAYMENT_SUCCESS = "پرداخت انجام شد ✅\nموجودی جدید: {balance}"

# دکمه‌های منوی تاریخچه تراکنش‌ها
HISTORY_TITLE = "📜 تاریخچه تراکنش‌ها:"
BUTTON_HISTORY_MONTH = "یک ماه اخیر"
BUTTON_HISTORY_CUSTOM = "انتخاب بازه دلخواه"
INVALID_HISTORY_DATE = (
    "تاریخ نامعتبر است. تاریخ را میلادی و به شکل YYYY-MM-DD "
    "(مثلاً 2026-12-19) و نه در آینده وارد کنید. دوباره وارد کنید."
)
BUTTON_HISTORY_ALL = "همه تراکنش‌های من"
NO_TRANSACTIONS = "تراکنشی ثبت نشده است."
BUTTON_SEARCH_MY_TRANSACTION = "جستجوی تراکنش با شماره"
TRANSACTION_SEARCH_NEXT = "\n\nشماره تراکنش بعدی را وارد کنید، یا برای خروج «🔙 بازگشت به منوی اصلی» را بزنید."
BUTTON_BACK = "🔙 بازگشت به منوی اصلی"
BUTTON_BACK_PREVIOUS = "🔙 بازگشت به منوی قبلی"
BACK_TO_MENU = "به منوی اصلی بازگشتید."
# پیام‌های انتخاب بازه زمانی تاریخچه
ASK_HISTORY_START_DATE = (
    "تاریخ شروع را وارد کنید.\n"
    "فرمت تاریخ: YYYY-MM-DD\n"
    "برای لغو /cancel را بزنید."
)

ASK_HISTORY_END_DATE = (
    "تاریخ پایان را وارد کنید.\n"
    "فرمت تاریخ: YYYY-MM-DD\n"
    "برای لغو /cancel را بزنید."
)

INVALID_HISTORY_RANGE = (
    "تاریخ پایان نمی‌تواند قبل از تاریخ شروع باشد. "
    "دوباره تاریخ پایان را وارد کنید."
)
LOGGED_OUT = "از حساب خود خارج شدید. برای ورود دوباره /start را بزنید."
USE_MENU = "متوجه نشدم. از دکمه‌های منو استفاده کنید یا /start را بزنید."

BUTTON_SWITCH_USER = "👤 منوی کاربری"
BUTTON_SWITCH_ADMIN = "🛠 منوی مدیریت"
SWITCHED_TO_USER = "به منوی کاربری رفتید."
SWITCHED_TO_ADMIN = "به منوی مدیریت رفتید."
ACCESS_DENIED = "شما دسترسی ادمین ندارید."
ASK_DEACTIVATE = "شماره حساب کاربری را که باید غیرفعال شود وارد کنید. /cancel برای لغو."
ASK_ACTIVATE = "شماره حساب کاربری را که باید فعال شود وارد کنید. /cancel برای لغو."
USER_NOT_FOUND = "کاربری با این شماره حساب پیدا نشد. دوباره وارد کنید یا /cancel را بزنید."
CANNOT_DEACTIVATE_SELF = "نمی‌توانید حساب خودتان را غیرفعال کنید."
USER_DEACTIVATED = "حساب غیرفعال شد ✅"
USER_ACTIVATED = "حساب فعال شد ✅"
ASK_TRANSACTION_ID = "شماره تراکنش را وارد کنید. /cancel برای لغو."
TRANSACTION_NOT_FOUND = "تراکنشی با این شماره پیدا نشد. دوباره وارد کنید یا /cancel را بزنید."

# نام فارسی نوع تراکنش و دسته پرداخت (کلیدها همان مقادیر enum دیتابیس‌اند)
TRANSACTION_TYPES = {"deposit": "واریز", "withdraw": "برداشت", "transfer": "انتقال", "payment": "پرداخت"}
PAYMENT_CATEGORIES = {
    "mobile_charge": "شارژ موبایل",
    "bill_payment": "پرداخت قبض",
    "internet_package": "بسته اینترنت",
    "gift_card": "کارت هدیه",
    "other": "سایر",
}

# متن دکمه‌ها؛ فایل‌های keyboards از همین‌جا می‌خوانند
BUTTON_BALANCE = "مشاهده موجودی"
BUTTON_PROFILE = "مشاهده پروفایل"
PROFILE = (
    "👤 پروفایل شما\n\n"
    "شماره حساب: {account_number}\n"
    "ایمیل: {email}\n"
    "موجودی: {balance}\n"
    "تاریخ ساخت حساب: {created_at}"
)
EMAIL_NOT_SET = "ثبت نشده"  # برای کاربرانی که قبل از اضافه شدن ایمیل ثبت‌نام کرده‌اند
BUTTON_DEPOSIT = "واریز وجه"
BUTTON_WITHDRAW = "برداشت وجه"
BUTTON_TRANSFER = "انتقال وجه"
BUTTON_PAYMENT = "پرداخت"
BUTTON_HISTORY = "تاریخچه تراکنش‌ها"
BUTTON_EXPENSE = "دنگ"
EXPENSE_MENU = "💸 دنگ (هزینه مشترک)\nیکی از گزینه‌ها را انتخاب کنید."
BUTTON_LOGOUT = "خروج از حساب"
BUTTON_USERS = "لیست کاربران"
BUTTON_ALL_TRANSACTIONS = "همه تراکنش‌ها"
BUTTON_RECENT_TRANSACTIONS = "تراکنش‌های اخیر"
BUTTON_SEARCH_TRANSACTION = "جستجوی تراکنش"
BUTTON_ACTIVATE = "فعال‌سازی کاربر"
BUTTON_DEACTIVATE = "غیرفعال‌سازی کاربر"

MENU_BUTTONS = [
    BUTTON_BALANCE,BUTTON_PROFILE, BUTTON_DEPOSIT, BUTTON_WITHDRAW, BUTTON_TRANSFER, BUTTON_PAYMENT,
    BUTTON_HISTORY,BUTTON_EXPENSE, BUTTON_LOGOUT, BUTTON_USERS, BUTTON_ALL_TRANSACTIONS,
    BUTTON_RECENT_TRANSACTIONS, BUTTON_SEARCH_TRANSACTION, BUTTON_ACTIVATE, BUTTON_DEACTIVATE,
    BUTTON_HISTORY_MONTH, BUTTON_HISTORY_CUSTOM, BUTTON_HISTORY_ALL,BUTTON_SEARCH_MY_TRANSACTION,BUTTON_BACK,BUTTON_BACK_PREVIOUS,BUTTON_SWITCH_USER, BUTTON_SWITCH_ADMIN,
]

GENERIC_ERROR = "خطایی رخ داد. لطفاً دوباره تلاش کنید."