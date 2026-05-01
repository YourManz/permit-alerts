from datetime import date
from unittest.mock import MagicMock, patch

from permit_alerts.db import get_conn
from permit_alerts.ingest import run_ingest

_PERMIT = {
    "permit_id": "BP-TEST-001",
    "city": "calgary",
    "address": "1 Test Ave SW",
    "postal_code": "T2P 1A1",
    "permit_type": "New Construction",
    "permit_class": "Residential",
    "status": "Issued",
    "issued_date": "2024-11-01",
    "description": "Test permit",
    "contractor": "Test Builder",
    "value_cad": 300000.0,
    "raw_json": "{}",
}


def _make_fetcher_cls(permits):
    mock = MagicMock()
    mock.return_value.fetch.return_value = permits
    return mock


def test_ingest_inserts_new_permit():
    fake_cls = _make_fetcher_cls([_PERMIT])
    with patch.dict("permit_alerts.ingest._FETCHERS", {"calgary": fake_cls}):
        counts = run_ingest(cities=["calgary"], since=date(2024, 11, 1))

    assert counts["calgary"] == 1
    conn = get_conn()
    row = conn.execute("SELECT * FROM permits WHERE permit_id='BP-TEST-001'").fetchone()
    assert row is not None
    assert row["city"] == "calgary"
    conn.close()


def test_ingest_deduplicates():
    fake_cls = _make_fetcher_cls([_PERMIT])
    with patch.dict("permit_alerts.ingest._FETCHERS", {"calgary": fake_cls}):
        first = run_ingest(cities=["calgary"], since=date(2024, 11, 1))

    fake_cls2 = _make_fetcher_cls([_PERMIT])
    with patch.dict("permit_alerts.ingest._FETCHERS", {"calgary": fake_cls2}):
        second = run_ingest(cities=["calgary"], since=date(2024, 11, 1))

    assert first["calgary"] == 1
    assert second["calgary"] == 0  # already exists, IGNORE fires
