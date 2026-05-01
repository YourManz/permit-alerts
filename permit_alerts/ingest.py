import logging
from datetime import date, datetime, timezone

from permit_alerts.db import get_conn
from permit_alerts.fetchers.calgary import CalgaryFetcher
from permit_alerts.fetchers.edmonton import EdmontonFetcher
from permit_alerts.fetchers.vancouver import VancouverFetcher

log = logging.getLogger(__name__)

_FETCHERS = {
    "calgary": CalgaryFetcher,
    "edmonton": EdmontonFetcher,
    "vancouver": VancouverFetcher,
}

_INSERT = """
INSERT OR IGNORE INTO permits
    (permit_id, city, address, postal_code, permit_type, permit_class,
     status, issued_date, description, contractor, value_cad, raw_json, fetched_at)
VALUES
    (:permit_id, :city, :address, :postal_code, :permit_type, :permit_class,
     :status, :issued_date, :description, :contractor, :value_cad, :raw_json, :fetched_at)
"""


def run_ingest(cities: list[str] | None = None, since: date | None = None) -> dict[str, int]:
    target_cities = cities or list(_FETCHERS.keys())
    if since is None:
        since = date.today().replace(day=1)  # default: start of current month

    fetched_at = datetime.now(timezone.utc).isoformat()
    counts = {}

    for city in target_cities:
        fetcher_cls = _FETCHERS.get(city)
        if not fetcher_cls:
            log.warning("Unknown city: %s", city)
            continue

        log.info("Fetching %s permits since %s", city, since)
        permits = fetcher_cls().fetch(since)
        inserted = 0

        conn = get_conn()
        with conn:
            for p in permits:
                p["fetched_at"] = fetched_at
                cursor = conn.execute(_INSERT, p)
                if cursor.rowcount:
                    inserted += 1
        conn.close()

        log.info("%s: %d new permits (of %d fetched)", city, inserted, len(permits))
        counts[city] = inserted

    return counts
