import os
import smtplib
import asyncio
from email.message import EmailMessage

class EmailService:

    def __init__(self):
        self.email_address = os.getenv("EMAIL_ADDRESS")
        self.email_password = os.getenv("EMAIL_APP_PASSWORD")

    def _send_email(self, to_email, subject, body): # ساخت پیام  و پروتکتده
        message = EmailMessage()
        message["From"] = self.email_address
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp: # متصل شدن به جیمیل از طریق پروتکل smtp
            smtp.login(self.email_address, self.email_password) # اهراز هویت 
            smtp.send_message(message)

    async def send_email(self, to_email, subject, body):
        await asyncio.to_thread( # چون عملیات ارسال ایمیل سینکه 
            self._send_email,
            to_email,
            subject,
            body
        )