import json
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from permit_alerts.fetchers.calgary import CalgaryFetcher
from permit_alerts.fetchers.edmonton import EdmontonFetcher
from permit_alerts.fetchers.vancouver import VancouverFetcher

FIXTURES = Path(__file__).parent.parent / "data" / "fixtures"


def _mock_session(payload):
    session = MagicMock()
    resp = MagicMock()
    resp.json.return_value = payload
    resp.raise_for_status.return_value = None
    session.get.return_value = resp
    return session


def test_calgary_fetcher_normalizes():
    raw = json.loads((FIXTURES / "calgary_sample.json").read_text())
    session = _mock_session(raw)
    permits = CalgaryFetcher(session=session).fetch(since=date(2024, 11, 1))

    assert len(permits) == 2
    p = permits[0]
    assert p["city"] == "calgary"
    assert p["permit_id"] == "BP2024-12345"
    assert p["permit_type"] == "New Construction"
    assert p["value_cad"] == 450000.0
    assert p["issued_date"] == "2024-11-01"


def test_edmonton_fetcher_normalizes():
    raw = json.loads((FIXTURES / "edmonton_sample.json").read_text())
    session = _mock_session(raw)
    permits = EdmontonFetcher(session=session).fetch(since=date(2024, 11, 1))

    assert len(permits) == 1
    p = permits[0]
    assert p["city"] == "edmonton"
    assert p["permit_id"] == "DP2024-00111"
    assert p["postal_code"] == "T5J 1W8"


def test_vancouver_fetcher_normalizes():
    raw = json.loads((FIXTURES / "vancouver_sample.json").read_text())
    session = _mock_session(raw)
    permits = VancouverFetcher(session=session).fetch(since=date(2024, 11, 1))

    assert len(permits) == 1
    p = permits[0]
    assert p["city"] == "vancouver"
    assert p["permit_id"] == "BP-2024-00999"
    assert p["value_cad"] == 2500000.0


def test_fetcher_stops_when_results_less_than_page():
    """Fetcher stops after first page when results < page size (no second request)."""
    page1 = json.loads((FIXTURES / "calgary_sample.json").read_text())
    # page1 has 2 rows, which is less than _PAGE (1000), so fetcher stops after 1 call
    session = _mock_session(page1)

    permits = CalgaryFetcher(session=session).fetch(since=date(2024, 11, 1))
    assert len(permits) == 2
    assert session.get.call_count == 1


def test_fetcher_paginates_full_pages():
    """Fetcher makes a second request when first page is exactly page size."""
    from permit_alerts.fetchers import calgary as calgary_mod
    original_page = calgary_mod._PAGE
    calgary_mod._PAGE = 2  # set page size to match fixture length

    page1 = json.loads((FIXTURES / "calgary_sample.json").read_text())  # 2 rows
    session = MagicMock()
    resp1, resp2 = MagicMock(), MagicMock()
    resp1.json.return_value = page1
    resp1.raise_for_status.return_value = None
    resp2.json.return_value = []
    resp2.raise_for_status.return_value = None
    session.get.side_effect = [resp1, resp2]

    try:
        permits = CalgaryFetcher(session=session).fetch(since=date(2024, 11, 1))
        assert len(permits) == 2
        assert session.get.call_count == 2
    finally:
        calgary_mod._PAGE = original_page
