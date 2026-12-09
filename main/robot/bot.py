import os 
from telegram.ext import Application , CommandHandler
from main.robot.handlers.start_handler import start
from dotenv import load_dotenv
load_dotenv()#کارش اینه که فایل .env رو پیدا کنه و اطلاعات داخلش رو بخونه و در اختیار محیط اجرای پایتون قرار بده
# وقتی load_dotenv() اجرا می‌شه، مقدار BOT_TOKEN رو وارد Environment Variables می‌کنه.
TOKEN=os.getenv('BOT_TOKEN')#کارش اینه که یک متغیر محیطی رو با اسم مشخص پیدا کنه و مقدارش رو بخونه

def build_application():
    if not TOKEN:
        raise ValueError('BOT_TOKEN not found')
    application = Application.builder().token(TOKEN).build() # اپلیکیشن میسازه
    application.add_handler(  #یعنی به اپلیکیشن می‌گیم چه دستورهایی رو بشناسه و برای هرکدوم چه کاری انجام بده.
        CommandHandler('start',start)  
    )
    return application


# ساخت ربات 