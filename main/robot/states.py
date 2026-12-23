"""حالت‌های (state) گفتگوهای چندمرحله‌ای ربات.

هر عدد یعنی «ربات الان منتظر چه پیامی از کاربر است».
فایل‌های start_handler و login_handler و register_handler همه از همین‌جا می‌خوانند
تا به هم import چرخشی نداشته باشند.
"""

LOGIN_PIN = 0  # منتظر PIN برای ورود
REGISTER_PIN = 1  # منتظر PIN برای ثبت‌نام
DEPOSIT_AMOUNT = 2  # منتظر مبلغ واریز
WITHDRAW_AMOUNT = 3  # منتظر مبلغ برداشت
TRANSFER_ACCOUNT = 4  # منتظر شماره حساب مقصد
TRANSFER_AMOUNT = 5  # منتظر مبلغ انتقال
PAYMENT_CATEGORY = 6  # منتظر نوع پرداخت
PAYMENT_AMOUNT = 7  # منتظر مبلغ پرداخت
ADMIN_DEACTIVATE = 8  # منتظر شماره حساب برای غیرفعال‌سازی
ADMIN_ACTIVATE = 9  # منتظر شماره حساب برای فعال‌سازی
ADMIN_TRANSACTION_ID = 10  # منتظر شماره تراکنش
HISTORY_START_DATE = 11  # منتظر تاریخ شروع
HISTORY_END_DATE = 12    # منتظر تاریخ پایان
USER_TRANSACTION_ID = 13  # منتظر شماره تراکنش (جستجوی کاربر)
REGISTER_EMAIL = 14  # منتظر ایمیل برای ثبت‌نام
EXPENSE_OWN_SHARE = 15  # منتظر سهم خود سازنده دنگ
EXPENSE_ACCOUNT = 16  # منتظر شماره حساب شرکت‌کننده
EXPENSE_AMOUNT = 17  # منتظر سهم شرکت‌کننده
EXPENSE_CONFIRM = 18  # منتظر تأیید نهایی دنگ
EXPENSE_PAY_ID = 19  # منتظر شماره دنگی که می‌خواهد سهمش را بپردازد
EXPENSE_PAY_CONFIRM = 20  # منتظر تأیید پرداخت سهم
EXPENSE_DELETE_ID = 21  # منتظر شماره دنگ برای حذف
EXPENSE_DELETE_CONFIRM = 22  # منتظر تأیید حذف
EXPENSE_EDIT_ID = 23
EXPENSE_EDIT_ASK_TOTAL = 24
EXPENSE_EDIT_TOTAL = 25
EXPENSE_EDIT_MENU = 26
EXPENSE_EDIT_ACCOUNT = 27
EXPENSE_EDIT_AMOUNT = 28
EXPENSE_EDIT_CONFIRM = 29
WITHDRAW_CATEGORY = 30  # منتظر دسته‌بندی برداشت