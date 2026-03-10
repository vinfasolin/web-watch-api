from __future__ import annotations

import logging

import httpx

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmailClient:
    def __init__(self) -> None:
        self.base_url = (settings.email_api_base_url or "").rstrip("/")
        self.api_key = settings.email_api_key
        self.enabled = bool(settings.email_enabled and self.base_url)

    def send_password_reset(self, email: str, code: str) -> None:
        from_name = settings.email_from_name or "Web Watch API"
        subject = f"{from_name} - código de redefinição de senha"
        text = f"Seu código de redefinição é: {code}"
        html = f"<p>Seu código de redefinição é: <strong>{code}</strong></p>"
        self.send_email(email=email, subject=subject, html=html, text=text)

    def send_email(self, email: str, subject: str, html: str, text: str | None = None) -> None:
        if not self.enabled:
            logger.info("Email disabled. Would send email to %s with subject %s", email, subject)
            return

        headers: dict[str, str] = {}
        if self.api_key:
            headers["X-Api-Key"] = self.api_key

        payload = {
            "to": email,
            "subject": subject,
            "html": html,
            "text": text or subject,
            "fromName": settings.email_from_name or "Web Watch API",
        }

        try:
            with httpx.Client(timeout=20.0, follow_redirects=True) as client:
                response = client.post(
                    f"{self.base_url}/send",
                    params=payload,
                    headers=headers,
                )
                response.raise_for_status()
        except Exception:
            logger.exception("Failed to send email via external PHP API")
            raise