from datetime import datetime, timezone

from permit_alerts.billing import create_subscriber
from permit_alerts.db import get_conn
from permit_alerts.matcher import find_matches

_NOW = datetime.now(timezone.utc).isoformat()

_PERMITS = [
    {
        "permit_id": "P001", "city": "calgary", "address": "1 Main St", "postal_code": "T2P 1A1",
        "permit_type": "New Construction", "permit_class": "Residential", "status": "Issued",
        "issued_date": "2024-11-01", "description": "", "contractor": "", "value_cad": None,
        "raw_json": "{}", "fetched_at": _NOW,
    },
    {
        "permit_id": "P002", "city": "edmonton", "address": "2 Jasper Ave", "postal_code": "T5J 1W8",
        "permit_type": "Renovation", "permit_class": "Commercial", "status": "Issued",
        "issued_date": "2024-11-02", "description": "", "contractor": "", "value_cad": None,
        "raw_json": "{}", "fetched_at": _NOW,
    },
]

_INSERT = """
INSERT INTO permits (permit_id, city, address, postal_code, permit_type, permit_class,
    status, issued_date, description, contractor, value_cad, raw_json, fetched_at)
VALUES (:permit_id, :city, :address, :postal_code, :permit_type, :permit_class,
    :status, :issued_date, :description, :contractor, :value_cad, :raw_json, :fetched_at)
"""


def _seed_permits():
    conn = get_conn()
    with conn:
        for p in _PERMITS:
            conn.execute(_INSERT, p)
    conn.close()


def test_match_by_city():
    _seed_permits()
    create_subscriber("test@example.com", cities="calgary")
    matches = find_matches()
    assert len(matches) == 1
    sub, permits = matches[0]
    assert sub["email"] == "test@example.com"
    assert all(p["city"] == "calgary" for p in permits)


def test_match_by_postal_prefix():
    _seed_permits()
    create_subscriber("test@example.com", cities="calgary", postal_prefixes="T2P")
    matches = find_matches()
    sub, permits = matches[0]
    assert len(permits) == 1
    assert permits[0]["postal_code"] == "T2P 1A1"


def test_no_match_wrong_prefix():
    _seed_permits()
    create_subscriber("test@example.com", cities="calgary", postal_prefixes="T3A")
    matches = find_matches()
    assert matches == []


def test_match_by_permit_type():
    _seed_permits()
    create_subscriber("test@example.com", cities="calgary,edmonton", permit_types="renovation")
    matches = find_matches()
    sub, permits = matches[0]
    assert len(permits) == 1
    assert permits[0]["permit_id"] == "P002"


def test_no_matches_when_all_notified():
    _seed_permits()
    create_subscriber("test@example.com", cities="calgary")
    conn = get_conn()
    with conn:
        conn.execute("UPDATE permits SET notified_at=?", (_NOW,))
    conn.close()
    assert find_matches() == []
