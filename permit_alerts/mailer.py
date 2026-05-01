import logging

import requests

from permit_alerts.paths import from_email, resend_api_key

log = logging.getLogger(__name__)

_RESEND_URL = "https://api.resend.com/emails"


def send_digest(to_email: str, subject: str, html_body: str) -> str | None:
    """
    Send an email via Resend. Returns the Resend message ID on success.
    If RESEND_API_KEY is not set, logs to stdout and returns None (dev mode).
    """
    api_key = resend_api_key()

    if not api_key:
        log.info("[DEV] Would send email to %s\nSubject: %s\n---\n%s", to_email, subject, html_body)
        return None

    resp = requests.post(
        _RESEND_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"from": from_email(), "to": [to_email], "subject": subject, "html": html_body},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json().get("id")
