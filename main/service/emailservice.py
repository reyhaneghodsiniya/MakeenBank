import os
import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
import httpx

logger = logging.getLogger(__name__)


class EmailService:

    def __init__(self):
        self.script_url = os.getenv("EMAIL_SCRIPT_URL")
        self.script_secret = os.getenv("EMAIL_SCRIPT_SECRET")
    
        self._tasks = set()
        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="email")

    def _send_email(self, to_email, subject, body):
        response = httpx.post(
            self.script_url,
            json={
                "secret": self.script_secret,
                "to": to_email,
                "subject": subject,
                "body": body,
            },
            follow_redirects=True,
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()
        if not result.get("ok"):
            raise RuntimeError(f"Email script error: {result.get('error')}")

    async def send_email(self, to_email, subject, body): 
        task = asyncio.create_task(self._send_in_background(to_email, subject, body))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _send_in_background(self, to_email, subject, body):
        try:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(self._executor, self._send_email, to_email, subject, body)
        except Exception:
            logger.exception("Sending email failed")

# import os
# import smtplib
# import asyncio
# from email.message import EmailMessage

# class EmailService:

#     def __init__(self):
#         self.email_address = os.getenv("EMAIL_ADDRESS")
#         self.email_password = os.getenv("EMAIL_APP_PASSWORD")

#     def _send_email(self, to_email, subject, body): # ساخت پیام  و پروتکتده
#         message = EmailMessage()
#         message["From"] = self.email_address
#         message["To"] = to_email
#         message["Subject"] = subject
#         message.set_content(body)

#         with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp: # متصل شدن به جیمیل از طریق پروتکل smtp
#             smtp.login(self.email_address, self.email_password) # اهراز هویت 
#             smtp.send_message(message)

#     async def send_email(self, to_email, subject, body):
#         await asyncio.to_thread( # چون عملیات ارسال ایمیل سینکه 
#             self._send_email,
#             to_email,
#             subject,
#             body
#         )