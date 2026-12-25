"""همه متن‌هایی که ربات به کاربر نشان می‌دهد، یک‌جا."""

WELCOME = "به MakeenBank خوش آمدید 🏦"
NOT_REGISTERED = "شما هنوز حساب ندارید. بیایید یک حساب بسازیم."
ASK_EMAIL = "ایمیل خود را وارد کنید تا اعلان‌ها برایتان ارسال شود، یا «⏭ رد کردن» را بزنید."
BUTTON_SKIP_EMAIL = "⏭ رد کردن"
ASK_REGISTER_PIN_NO_EMAIL = "بدون ایمیل ادامه می‌دهیم.\nحالا یک PIN ده‌رقمی عددی انتخاب و ارسال کنید."
INVALID_EMAIL = "ایمیل نامعتبر است. یک ایمیل درست، مثل name@example.com، وارد کنید."
EMAIL_ALREADY_USED = "این ایمیل قبلاً برای حساب دیگری ثبت شده است. ایمیل دیگری وارد کنید."
ASK_REGISTER_PIN = "ایمیل ثبت شد ✅\nحالا یک PIN ده‌رقمی عددی انتخاب و ارسال کنید."
REGISTER_SUCCESS = (
    "ثبت‌نام با موفقیت انجام شد ✅\n"
    "شماره حساب شما: {account_number}"
)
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

INVALID_CATEGORY = "لطفاً یکی از گزینه‌های کیبورد را انتخاب کنید یا /cancel را بزنید."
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
BUTTON_EMAIL_ADD = "➕ افزودن ایمیل"
BUTTON_EMAIL_CHANGE = "✏️ تغییر ایمیل"
ASK_NEW_EMAIL = "ایمیل جدید را وارد کنید.\nبرای انصراف «🔙 بازگشت به منوی اصلی» را بزنید."
SAME_EMAIL = "این ایمیل فعلی شماست. ایمیل دیگری وارد کنید یا بازگشت را بزنید."
EMAIL_SAVED = "ایمیل ذخیره شد ✅\nایمیل شما: {email}"
BUTTON_DEPOSIT = "واریز وجه"
BUTTON_WITHDRAW = "برداشت وجه"
BUTTON_TRANSFER = "انتقال وجه"
BUTTON_CHART = "📊 نمودار هزینه‌ها"
EXPENSE_CHART_CAPTION = "برداشت‌های یک ماه اخیر شما به تفکیک دسته‌بندی"
NO_EXPENSES_FOR_CHART = "در یک ماه اخیر برداشتی با دسته‌بندی ثبت نشده است."
BUTTON_HISTORY = "تاریخچه تراکنش‌ها"
BUTTON_EXPENSE = "دنگ"
EXPENSE_MENU = "💸 دنگ (هزینه مشترک)\nیکی از گزینه‌ها را انتخاب کنید."
BUTTON_EXPENSE_NEW = "➕ ثبت دنگ جدید"
BUTTON_EXPENSE_FINISH = "✅ پایان انتخاب شرکت‌کننده‌ها"
BUTTON_EXPENSE_CONFIRM = "✅ تأیید و ثبت دنگ"
BUTTON_EXPENSE_CANCEL = "❌ لغو دنگ"
ASK_EXPENSE_OWN_SHARE = "سهم خودتان از این دنگ چقدر است؟ مبلغ را وارد کنید.\nبرای لغو «لغو دنگ» را بزنید."
ASK_EXPENSE_FIRST_ACCOUNT = "شماره حساب اولین شرکت‌کننده را وارد کنید."
ASK_EXPENSE_AMOUNT = "سهم شرکت‌کننده با شماره حساب {account_number} چقدر است؟ مبلغ را وارد کنید."
EXPENSE_PROGRESS = (
    "شرکت‌کننده‌ها تا اینجا:\n{lines}\n\nجمع کل: {total}\n\n"
    "شماره حساب شرکت‌کننده بعدی را وارد کنید، یا «پایان انتخاب شرکت‌کننده‌ها» را بزنید."
)
EXPENSE_SUMMARY = (
    "خلاصه دنگ:\n{lines}\n\nمبلغ کل: {total}\n\n"
    "⚠️ کل مبلغ همین حالا از حساب شما کم می‌شود و هر شرکت‌کننده سهمش را بعداً به شما پرداخت می‌کند.\n"
    "تأیید می‌کنید؟"
)
EXPENSE_YOU = "شما"
EXPENSE_ACCOUNT_NOT_FOUND = "حسابی با این شماره پیدا نشد یا غیرفعال است. شماره حساب دیگری وارد کنید."
EXPENSE_SELF_ACCOUNT = "شما خودتان به‌طور خودکار در دنگ هستید. شماره حساب شخص دیگری را وارد کنید."
EXPENSE_ALREADY_ADDED = "این شماره حساب قبلاً اضافه شده است. شماره حساب دیگری وارد کنید."
EXPENSE_TOO_MANY = "حداکثر {max} نفر (با خودتان) می‌توانند در یک دنگ باشند. «پایان انتخاب شرکت‌کننده‌ها» را بزنید."
EXPENSE_NEED_PARTICIPANT = "حداقل یک شرکت‌کننده دیگر لازم است. شماره حساب او را وارد کنید."
EXPENSE_INSUFFICIENT = "موجودی شما برای پرداخت کل مبلغ ({total}) کافی نیست.\nموجودی شما: {balance}\n«لغو دنگ» را بزنید و دوباره با مبلغ کمتر شروع کنید."
EXPENSE_INVALID = "اطلاعات دنگ نامعتبر است. دوباره تلاش کنید."
EXPENSE_CREATED = "دنگ شماره {expense_id} ثبت شد ✅\nمبلغ کل: {total}\nموجودی جدید شما: {balance}"
EXPENSE_CANCELLED = "ثبت دنگ لغو شد."
EXPENSE_USE_BUTTONS ="برای ادامه از دکمه‌های «تأیید و ثبت دنگ» یا «لغو دنگ» استفاده کنید."
BUTTON_EXPENSE_DEBTS = "📋 بدهی‌های من"
BUTTON_EXPENSE_CREDITS = "💰 طلب‌های من"
EXPENSE_DEBTS_TITLE = "📋 بدهی‌های پرداخت‌نشده شما:"
EXPENSE_CREDITS_TITLE = "💰 طلب‌های پرداخت‌نشده شما:"
EXPENSE_NO_DEBTS = "شما هیچ بدهی پرداخت‌نشده‌ای ندارید 🎉"
EXPENSE_NO_CREDITS = "هیچ‌کس به شما بدهکار نیست."
EXPENSE_DEBT_LINE = "دنگ #{expense_id} | به حساب {account_number} | {amount} | {created_at}"
EXPENSE_CREDIT_LINE = "دنگ #{expense_id} | از حساب {account_number} | {amount} | {created_at}"
EXPENSE_LIST_TOTAL = "جمع کل: {total}"
BUTTON_EXPENSE_PAY = "💳 پرداخت سهم"
BUTTON_EXPENSE_PAY_CONFIRM = "✅ تأیید و پرداخت"
BUTTON_EXPENSE_PAY_CANCEL = "❌ لغو پرداخت"
ASK_EXPENSE_PAY_ID = "شماره دنگی را که می‌خواهید سهمش را بپردازید وارد کنید (مثلاً 5).\nبرای لغو «لغو پرداخت» را بزنید."
EXPENSE_PAY_INVALID_ID = "این شماره جزو بدهی‌های شما نیست. یکی از شماره‌های لیست را وارد کنید."
EXPENSE_PAY_SUMMARY = (
    "پرداخت سهم دنگ #{expense_id}\n"
    "مبلغ: {amount}\n"
    "به حساب: {account_number}\n"
    "موجودی شما: {balance}\n\n"
    "تأیید می‌کنید؟"
)
EXPENSE_PAY_INSUFFICIENT = "موجودی شما ({balance}) برای پرداخت {amount} کافی نیست.\nاول حساب خود را شارژ کنید، بعد دوباره از «پرداخت سهم» استفاده کنید."
EXPENSE_PAY_CREDITOR_INACTIVE = "حساب دریافت‌کننده غیرفعال است و پرداخت ممکن نیست. با پشتیبانی تماس بگیرید."
EXPENSE_PAY_ALREADY = "این سهم قبلاً پرداخت شده یا دیگر وجود ندارد."
EXPENSE_PAID = "پرداخت انجام شد ✅\nسهم شما از دنگ #{expense_id} ({amount}) به حساب {account_number} منتقل شد.\nموجودی جدید: {balance}"
EXPENSE_PAY_CANCELLED = "پرداخت لغو شد."
EXPENSE_PAY_USE_BUTTONS = "برای ادامه از دکمه‌های «تأیید و پرداخت» یا «لغو پرداخت» استفاده کنید."
BUTTON_LOGOUT = "خروج از حساب"
BUTTON_USERS = "لیست کاربران"
BUTTON_ALL_TRANSACTIONS = "همه تراکنش‌ها"
BUTTON_RECENT_TRANSACTIONS = "تراکنش‌های اخیر"
BUTTON_SEARCH_TRANSACTION = "جستجوی تراکنش"
BUTTON_ACTIVATE = "فعال‌سازی کاربر"
BUTTON_DEACTIVATE = "غیرفعال‌سازی کاربر"

BUTTON_EXPENSE_MINE = "📂 دنگ‌های من"
MY_EXPENSES_TITLE = "📂 دنگ‌هایی که ساخته‌اید:"
MY_EXPENSES_EMPTY = "شما هنوز دنگی نساخته‌اید."
MY_EXPENSE_HEADER = "\nدنگ #{expense_id} | مبلغ کل: {total} | {created_at}"
MY_EXPENSE_LINE = "• {who}: {amount} {status}"
MY_EXPENSE_OWN = "(سهم خودتان)"
MY_EXPENSE_PAID = "✅ پرداخت شده"
MY_EXPENSE_UNPAID = "⏳ پرداخت نشده"

BUTTON_EXPENSE_DELETE = "🗑 حذف دنگ"
BUTTON_EXPENSE_DELETE_CONFIRM = "✅ تأیید حذف"
BUTTON_EXPENSE_DELETE_CANCEL = "❌ انصراف از حذف"
ASK_EXPENSE_DELETE_ID = "شماره دنگی را که می‌خواهید حذف کنید وارد کنید."
EXPENSE_DELETE_INVALID_ID = "این شماره جزو دنگ‌های ساخته‌شده توسط شما نیست. دوباره وارد کنید."
EXPENSE_DELETE_HAS_PAID = "کسی سهمش را در این دنگ پرداخته، پس قابل حذف نیست. شماره دیگری وارد کنید یا انصراف دهید."
EXPENSE_DELETE_SUMMARY = "دنگ #{expense_id} حذف و مبلغ {total} به حساب شما برمی‌گردد. تأیید می‌کنید؟"
EXPENSE_DELETE_USE_BUTTONS = "برای ادامه از دکمه‌های «تأیید حذف» یا «انصراف از حذف» استفاده کنید."
EXPENSE_DELETE_FAILED = "حذف ممکن نیست: دنگ دیگر وجود ندارد یا کسی سهمش را پرداخته است."
EXPENSE_DELETED = "دنگ #{expense_id} حذف شد ✅\nموجودی جدید: {balance}"
EXPENSE_DELETE_CANCELLED = "حذف لغو شد."

BUTTON_EXPENSE_EDIT = "✏️ ویرایش دنگ"
BUTTON_EXPENSE_EDIT_YES = "بله، مبلغ کل تغییر کند"
BUTTON_EXPENSE_EDIT_NO = "خیر، مبلغ کل ثابت بماند"
BUTTON_EXPENSE_EDIT_SHARE = "تغییر سهم"
BUTTON_EXPENSE_EDIT_ADD = "افزودن نفر"
BUTTON_EXPENSE_EDIT_REMOVE = "حذف نفر"
BUTTON_EXPENSE_EDIT_SAVE = "💾 ذخیره تغییرات"
BUTTON_EXPENSE_EDIT_CONFIRM = "✅ تأیید ویرایش"
BUTTON_EXPENSE_EDIT_CANCEL = "❌ انصراف از ویرایش"
ASK_EXPENSE_EDIT_ID = "شماره دنگی را که می‌خواهید ویرایش کنید وارد کنید."
ASK_EXPENSE_EDIT_CHANGE_TOTAL = "مبلغ کل فعلی: {total}\nمی‌خواهید مبلغ کل تغییر کند؟"
ASK_EXPENSE_EDIT_TOTAL = "مبلغ کل جدید را وارد کنید."
ASK_EXPENSE_EDIT_SHARE_ACCOUNT = "شماره حساب کسی را که سهمش تغییر می‌کند وارد کنید (برای سهم خودتان، شماره حساب خودتان)."
ASK_EXPENSE_EDIT_ADD_ACCOUNT = "شماره حساب نفر جدید را وارد کنید."
ASK_EXPENSE_EDIT_REMOVE_ACCOUNT = "شماره حساب کسی را که می‌خواهید حذف شود وارد کنید."
EXPENSE_EDIT_STATE = "ویرایش دنگ #{expense_id}\nمبلغ کل: {total}\n{lines}\n\n{status}"
EXPENSE_EDIT_REMAINING = "⚠️ {amount} از مبلغ کل هنوز بین افراد تقسیم نشده است."
EXPENSE_EDIT_OVER = "⚠️ جمع سهم‌ها {amount} بیشتر از مبلغ کل است."
EXPENSE_EDIT_BALANCED = "✅ جمع سهم‌ها با مبلغ کل برابر است."
EXPENSE_EDIT_MISMATCH = "اول سهم‌ها را طوری تنظیم کنید که جمعشان برابر مبلغ کل شود."
EXPENSE_EDIT_NEED_PARTICIPANT = "حداقل یک نفر غیر از خودتان باید در دنگ باشد. اگر دنگ را نمی‌خواهید، حذفش کنید."
EXPENSE_EDIT_NO_CHANGE = "هنوز چیزی تغییر نکرده است."
EXPENSE_EDIT_NOT_IN = "این شماره حساب در این دنگ نیست. دوباره وارد کنید."
EXPENSE_EDIT_CANNOT_REMOVE_SELF = "خودتان را نمی‌توانید حذف کنید. شماره حساب دیگری وارد کنید."
EXPENSE_EDIT_FULL = "حداکثر {max} نفر می‌توانند در یک دنگ باشند."
EXPENSE_EDIT_HAS_PAID = "کسی سهمش را در این دنگ پرداخته، پس قابل ویرایش نیست. شماره دیگری وارد کنید یا انصراف دهید."
EXPENSE_EDIT_WILL_WITHDRAW = "مبلغ {amount} از حساب شما کم می‌شود."
EXPENSE_EDIT_WILL_DEPOSIT = "مبلغ {amount} به حساب شما برمی‌گردد."
EXPENSE_EDIT_NO_MONEY = "موجودی شما تغییری نمی‌کند."
EXPENSE_EDIT_SUMMARY = "{money}\nتغییرات ذخیره شود؟"
EXPENSE_EDIT_USE_BUTTONS = "برای ادامه از دکمه‌ها استفاده کنید."
EXPENSE_EDIT_INSUFFICIENT = "موجودی شما برای افزایش مبلغ کافی نیست."
EXPENSE_EDIT_FAILED = "ویرایش انجام نشد: دنگ دیگر وجود ندارد یا کسی سهمش را پرداخته است."
EXPENSE_EDITED = "دنگ #{expense_id} ویرایش شد ✅\nموجودی شما: {balance}"
EXPENSE_EDIT_CANCELLED = "ویرایش لغو شد."


WITHDRAW_CATEGORIES = {
    "food": "🍔 خوراک",
    "shopping": "👗 پوشاک",
    "transport": "🚕 حمل‌ونقل",
    "health": "💊 سلامت و درمان",
    "services": "🛠️ خدمات",
    "cash_withdrawal": "💵 برداشت نقدی",
    "other": "📦 سایر",
}
ASK_WITHDRAW_CATEGORY = "دسته‌بندی برداشت را انتخاب کنید. برای لغو /cancel را بزنید."



MENU_BUTTONS = [
    BUTTON_EXPENSE_EDIT,
    BUTTON_EXPENSE_EDIT_YES,
    BUTTON_EXPENSE_EDIT_NO,
    BUTTON_EXPENSE_EDIT_SHARE,
    BUTTON_EXPENSE_EDIT_ADD,
    BUTTON_EXPENSE_EDIT_REMOVE,
    BUTTON_EXPENSE_EDIT_SAVE,
    BUTTON_EXPENSE_EDIT_CONFIRM,
    BUTTON_EXPENSE_EDIT_CANCEL,
    BUTTON_EXPENSE_DELETE, BUTTON_EXPENSE_DELETE_CONFIRM, BUTTON_EXPENSE_DELETE_CANCEL,
    BUTTON_EXPENSE_MINE,BUTTON_EMAIL_ADD, BUTTON_EMAIL_CHANGE,
    BUTTON_BALANCE,BUTTON_PROFILE, BUTTON_DEPOSIT, BUTTON_WITHDRAW, BUTTON_TRANSFER,BUTTON_CHART,
    BUTTON_HISTORY,BUTTON_EXPENSE, BUTTON_EXPENSE_NEW, BUTTON_EXPENSE_FINISH,BUTTON_EXPENSE_CONFIRM,
    BUTTON_EXPENSE_CANCEL, BUTTON_EXPENSE_DEBTS, BUTTON_EXPENSE_CREDITS,BUTTON_EXPENSE_PAY, BUTTON_EXPENSE_PAY_CONFIRM, BUTTON_EXPENSE_PAY_CANCEL, BUTTON_LOGOUT, BUTTON_USERS, BUTTON_ALL_TRANSACTIONS,BUTTON_RECENT_TRANSACTIONS,
    BUTTON_SEARCH_TRANSACTION, BUTTON_ACTIVATE, BUTTON_DEACTIVATE,BUTTON_HISTORY_MONTH, BUTTON_HISTORY_CUSTOM,
    BUTTON_HISTORY_ALL,BUTTON_SEARCH_MY_TRANSACTION,BUTTON_BACK,BUTTON_BACK_PREVIOUS,BUTTON_SWITCH_USER, BUTTON_SWITCH_ADMIN,
]

GENERIC_ERROR = "خطایی رخ داد. لطفاً دوباره تلاش کنید."