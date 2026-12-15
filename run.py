import asyncio
import sys

# درایور async دیتابیس (psycopg) روی ویندوز با حلقه پیش‌فرض کار نمی‌کند
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from main.robot.bot import build_application


def main():
    application = build_application()
    application.run_polling()  # ربات را آماده دریافت پیام می‌کند


if __name__ == "__main__":
    main()