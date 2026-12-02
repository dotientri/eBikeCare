import asyncio
import html
import json
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from app.core.config import (
    MAGIC_LINK_URL,
    RESEND_API_KEY,
    RESEND_FROM_EMAIL,
)


def _send_message(recipient: str, token: str, expires_in_seconds: int) -> None:
    if not RESEND_API_KEY:
        raise RuntimeError("resend_api_key_not_configured")

    parsed_url = urlsplit(MAGIC_LINK_URL)
    query = dict(parse_qsl(parsed_url.query))
    query["token"] = token
    verification_url = urlunsplit(
        parsed_url._replace(query=urlencode(query))
    )
    safe_url = html.escape(verification_url, quote=True)
    expiry_minutes = max(1, expires_in_seconds // 60)
    text = (
        "Nhấn vào liên kết sau để xác thực tài khoản EV Care:\n"
        f"{verification_url}\n"
        f"Liên kết có hiệu lực trong {expiry_minutes} phút."
    )
    payload = {
        "from": RESEND_FROM_EMAIL,
        "to": [recipient],
        "subject": "Xác thực tài khoản EV Care",
        "html": (
            '<p>Chào bạn,</p>'
            '<p>Nhấn nút bên dưới để xác thực tài khoản EV Care:</p>'
            f'<p><a href="{safe_url}">Xác thực tài khoản</a></p>'
            f"<p>Liên kết có hiệu lực trong {expiry_minutes} phút.</p>"
            "<p>Nếu bạn không tạo tài khoản, hãy bỏ qua email này.</p>"
        ),
        "text": text,
    }
    request = Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {RESEND_API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=15) as response:
            if response.status < 200 or response.status >= 300:
                raise RuntimeError(f"resend_email_failed:{response.status}")
    except HTTPError as error:
        raise RuntimeError(f"resend_email_failed:{error.code}") from error
    except URLError as error:
        raise RuntimeError("resend_email_request_failed") from error


async def send_email_magic_link(
    recipient: str,
    token: str,
    expires_in_seconds: int,
) -> None:
    await asyncio.to_thread(
        _send_message,
        recipient,
        token,
        expires_in_seconds,
    )