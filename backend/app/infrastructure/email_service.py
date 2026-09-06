import asyncio
import smtplib
from email.message import EmailMessage

from app.infrastructure.config import (
    SMTP_FROM_EMAIL,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USE_TLS,
    SMTP_USERNAME,
)


def _send_message(recipient: str, subject: str, body: str) -> None:
    if not SMTP_HOST or not SMTP_USERNAME or not SMTP_PASSWORD or not SMTP_FROM_EMAIL:
        raise RuntimeError("smtp_not_configured")

    message = EmailMessage()
    message["From"] = SMTP_FROM_EMAIL
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
        if SMTP_USE_TLS:
            server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.send_message(message)


async def send_email_otp(recipient: str, otp: str, expires_in_seconds: int) -> None:
    await asyncio.to_thread(
        _send_message,
        recipient,
        "Xac thuc tai khoan - ma OTP",
        f"Ma OTP cua ban la: {otp}\nMa co hieu luc trong {expires_in_seconds // 60} phut.\nKhong chia se ma nay cho nguoi khac.",
    )