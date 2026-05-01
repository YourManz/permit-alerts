from permit_alerts.digest import build_digest

_SUB = {"email": "test@example.com", "cities": "calgary", "plan": "basic"}

_PERMITS = [
    {
        "city": "calgary", "address": "1 Main St SW", "permit_type": "New Construction",
        "value_cad": 450000.0, "issued_date": "2024-11-01", "permit_id": "BP-001",
    },
    {
        "city": "calgary", "address": "2 Centre St N", "permit_type": "Renovation",
        "value_cad": None, "issued_date": "2024-11-02", "permit_id": "BP-002",
    },
]


def test_digest_contains_addresses():
    html = build_digest(_SUB, _PERMITS)
    assert "1 Main St SW" in html
    assert "2 Centre St N" in html


def test_digest_formats_value():
    html = build_digest(_SUB, _PERMITS)
    assert "$450,000" in html
    assert "—" in html  # None value renders as dash


def test_digest_shows_permit_count():
    html = build_digest(_SUB, _PERMITS)
    assert "2 new permits" in html


def test_digest_single_permit_grammar():
    html = build_digest(_SUB, [_PERMITS[0]])
    assert "1 new permit</h1>" in html  # h1 uses singular, not "permits"


def test_digest_groups_by_city():
    permits = _PERMITS + [{
        "city": "edmonton", "address": "789 Jasper Ave", "permit_type": "New Construction",
        "value_cad": 200000.0, "issued_date": "2024-11-01", "permit_id": "DP-001",
    }]
    html = build_digest(_SUB, permits)
    assert "<h2" in html
    assert "Calgary" in html
    assert "Edmonton" in html
