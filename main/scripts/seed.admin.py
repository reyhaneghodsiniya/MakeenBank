import getpass
import os
import secrets
import sys

import bcrypt
import psycopg
from dotenv import load_dotenv

load_dotenv()

# شماره حساب ثابت برای ادمین (۱۶ رقم). بعداً که تولید شماره حساب را بنویسیم
# شماره‌های کاربران عادی از این الگو جدا خواهد بود.
ADMIN_ACCOUNT_NUMBER = "1031104620"  # برای ادمین اول؛ ادمین‌های بعدی شماره تصادفی می‌گیرند


def read_telegram_id() -> int:
    raw = input("Telegram numeric ID of the admin: ").strip()
    if not raw.isdigit():
        sys.exit(" Telegram ID must be a number.")
    return int(raw)


def read_pin() -> str:
    # getpass باعث می‌شود PIN هنگام تایپ روی صفحه نمایش داده نشود
    pin = getpass.getpass("PIN (exactly 10 digits): ")
    if not pin.isdigit() or len(pin) != 10:
        sys.exit("" \
        " PIN must contain exactly 10 digits.")
    return pin


def main():
    telegram_id = read_telegram_id()
    pin = read_pin()

    # همان روش هش‌کردن UserService.register
    hashed_pin = bcrypt.hashpw(pin.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5,
    ) as conn:
        account_number = ADMIN_ACCOUNT_NUMBER
        while conn.execute("SELECT 1 FROM users WHERE account_number = %s", (account_number,)).fetchone():
            account_number = "".join(secrets.choice("0123456789") for _ in range(10))

        row = conn.execute(
            """
            INSERT INTO users (telegram_id, pin, account_number, role)
            VALUES (%s, %s, %s, 'admin')
            ON CONFLICT (telegram_id) DO NOTHING
            RETURNING user_id
            """,
            (telegram_id, hashed_pin, account_number),
        ).fetchone()

    if row is None:
        print("A user with this Telegram ID already exists. Nothing was changed.")
    else:
        print(f"Admin created with user_id={row[0]}")


if __name__ == "__main__":
    main()