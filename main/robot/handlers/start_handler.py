
from telegram import Update
from telegram.ext import ContextTypes

#هر اتفاقی که در تلگرام برای ربات می‌افته و به ربات گزارش می‌شه، در قالب یک Update به برنامه ما می‌رسه
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE): #	امکانات و اطلاعات کمکی برای اجرای Handler
    await update.message.reply_text( #یعنی به پیام کاربر پاسخ متنی بده.
        "hello welcome to makeen"
    )

    
