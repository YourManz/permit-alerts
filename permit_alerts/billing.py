import logging
from datetime import datetime, timezone

from permit_alerts.db import get_conn

log = logging.getLogger(__name__)


def handle_stripe_event(event: dict) -> str:
    etype = event.get("type", "")
    obj = event.get("data", {}).get("object", {})

    if etype in ("customer.subscription.created", "invoice.payment_succeeded"):
        return _activate(obj)
    if etype in ("customer.subscription.deleted", "invoice.payment_failed"):
        return _deactivate(obj)

    log.debug("Unhandled Stripe event type: %s", etype)
    return "ignored"


def _activate(obj: dict) -> str:
    customer_id = obj.get("customer")
    sub_id = obj.get("id") or obj.get("subscription")
    if not customer_id:
        return "missing_customer"

    now = datetime.now(timezone.utc).isoformat()
    conn = get_conn()
    with conn:
        conn.execute(
            """UPDATE subscribers
               SET status='active', stripe_sub_id=COALESCE(stripe_sub_id, :sub_id), updated_at=:now
               WHERE stripe_customer_id=:cid""",
            {"cid": customer_id, "sub_id": sub_id, "now": now},
        )
    conn.close()
    log.info("Activated subscriber for Stripe customer %s", customer_id)
    return "activated"


def _deactivate(obj: dict) -> str:
    customer_id = obj.get("customer")
    if not customer_id:
        return "missing_customer"

    now = datetime.now(timezone.utc).isoformat()
    conn = get_conn()
    with conn:
        conn.execute(
            "UPDATE subscribers SET status='cancelled', updated_at=:now WHERE stripe_customer_id=:cid",
            {"cid": customer_id, "now": now},
        )
    conn.close()
    log.info("Deactivated subscriber for Stripe customer %s", customer_id)
    return "deactivated"


def create_subscriber(email: str, cities: str, postal_prefixes: str = "",
                      permit_types: str = "", plan: str = "basic",
                      stripe_customer_id: str = "") -> int:
    now = datetime.now(timezone.utc).isoformat()
    conn = get_conn()
    with conn:
        cursor = conn.execute(
            """INSERT INTO subscribers
               (email, stripe_customer_id, plan, status, cities, postal_prefixes, permit_types, created_at, updated_at)
               VALUES (?, ?, ?, 'active', ?, ?, ?, ?, ?)""",
            (email, stripe_customer_id, plan, cities, postal_prefixes, permit_types, now, now),
        )
        row_id = cursor.lastrowid
    conn.close()
    return row_id
