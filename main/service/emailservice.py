import os
import asyncio
import logging

import httpx

logger = logging.getLogger(__name__)


class EmailService:

    def __init__(self):
        self.script_url = os.getenv("EMAIL_SCRIPT_URL")
        self.script_secret = os.getenv("EMAIL_SCRIPT_SECRET")
        # کارهای ارسال در حال اجرا؛ نگه‌شان می‌داریم تا پایتون وسط کار حذفشان نکند
        self._tasks = set()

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
        # ارسال را در پس‌زمینه شروع می‌کنیم و منتظر جواب گوگل نمی‌مانیم
        task = asyncio.create_task(self._send_in_background(to_email, subject, body))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _send_in_background(self, to_email, subject, body):
        try:
            await asyncio.to_thread(self._send_email, to_email, subject, body)
        except Exception:
            logger.exception("Sending email failed")