from permit_alerts.billing import create_subscriber, handle_stripe_event
from permit_alerts.db import get_conn


def _make_event(event_type: str, customer_id: str, sub_id: str = "sub_123") -> dict:
    return {
        "type": event_type,
        "data": {"object": {"customer": customer_id, "id": sub_id}},
    }


def test_activate_on_subscription_created():
    create_subscriber("user@example.com", cities="calgary", stripe_customer_id="cus_abc")
    conn = get_conn()
    with conn:
        conn.execute("UPDATE subscribers SET status='cancelled' WHERE email='user@example.com'")
    conn.close()

    result = handle_stripe_event(_make_event("customer.subscription.created", "cus_abc"))
    assert result == "activated"

    conn = get_conn()
    row = conn.execute("SELECT status FROM subscribers WHERE email='user@example.com'").fetchone()
    conn.close()
    assert row["status"] == "active"


def test_deactivate_on_subscription_deleted():
    create_subscriber("user2@example.com", cities="edmonton", stripe_customer_id="cus_xyz")
    result = handle_stripe_event(_make_event("customer.subscription.deleted", "cus_xyz"))
    assert result == "deactivated"

    conn = get_conn()
    row = conn.execute("SELECT status FROM subscribers WHERE email='user2@example.com'").fetchone()
    conn.close()
    assert row["status"] == "cancelled"


def test_unknown_event_ignored():
    result = handle_stripe_event({"type": "charge.succeeded", "data": {"object": {}}})
    assert result == "ignored"


def test_missing_customer_returns_error():
    result = handle_stripe_event(_make_event("customer.subscription.deleted", ""))
    assert result == "missing_customer"
