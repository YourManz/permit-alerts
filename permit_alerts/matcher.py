from permit_alerts.db import get_conn


def find_matches() -> list[tuple[dict, list[dict]]]:
    """
    Returns [(subscriber, [permit, ...]), ...] for all active subscribers
    that have unnotified permits matching their preferences.
    """
    conn = get_conn()

    subscribers = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM subscribers WHERE status = 'active'"
        ).fetchall()
    ]

    unnotified = [
        dict(r)
        for r in conn.execute(
            "SELECT * FROM permits WHERE notified_at IS NULL"
        ).fetchall()
    ]

    conn.close()

    results = []
    for sub in subscribers:
        matched = _match_permits(sub, unnotified)
        if matched:
            results.append((sub, matched))

    return results


def _match_permits(sub: dict, permits: list[dict]) -> list[dict]:
    cities = {c.strip().lower() for c in (sub["cities"] or "").split(",") if c.strip()}

    prefixes = None
    if sub.get("postal_prefixes"):
        prefixes = {p.strip().upper() for p in sub["postal_prefixes"].split(",") if p.strip()}

    types = None
    if sub.get("permit_types"):
        types = {t.strip().lower() for t in sub["permit_types"].split(",") if t.strip()}

    matched = []
    for p in permits:
        if p["city"].lower() not in cities:
            continue
        if prefixes:
            postal = (p.get("postal_code") or "").upper().replace(" ", "")
            if not any(postal.startswith(prefix.replace(" ", "")) for prefix in prefixes):
                continue
        if types:
            ptype = (p.get("permit_type") or "").lower()
            if not any(t in ptype for t in types):
                continue
        matched.append(p)

    return matched
