import json
from datetime import date

import requests

from permit_alerts.fetchers.base import PermitFetcher
from permit_alerts.paths import socrata_app_token

# https://data.edmonton.ca/resource/2ccn-pwtu.json  (Development Permits)
_ENDPOINT = "https://data.edmonton.ca/resource/2ccn-pwtu.json"
_PAGE = 1000


class EdmontonFetcher(PermitFetcher):
    city = "edmonton"

    def __init__(self, session: requests.Session | None = None):
        self._session = session or requests.Session()
        token = socrata_app_token()
        if token:
            self._session.headers["X-App-Token"] = token

    def fetch(self, since: date) -> list[dict]:
        results = []
        offset = 0
        since_str = since.isoformat()

        while True:
            params = {
                "$where": f"date_approved >= '{since_str}'",
                "$limit": _PAGE,
                "$offset": offset,
                "$order": "date_approved DESC",
            }
            resp = self._session.get(_ENDPOINT, params=params, timeout=30)
            resp.raise_for_status()
            rows = resp.json()
            if not rows:
                break
            for row in rows:
                results.append(self._normalize(row))
            if len(rows) < _PAGE:
                break
            offset += _PAGE

        return results

    def _normalize(self, row: dict) -> dict:
        return {
            "permit_id": row.get("developmentpermitno", ""),
            "city": self.city,
            "address": row.get("location", ""),
            "postal_code": (row.get("postal_code") or "").strip(),
            "permit_type": row.get("permit_type", ""),
            "permit_class": row.get("zoning", ""),
            "status": row.get("permit_status", ""),
            "issued_date": (row.get("date_approved") or "")[:10],
            "description": row.get("sdab_description", ""),
            "contractor": row.get("applicant_name", ""),
            "value_cad": None,
            "raw_json": json.dumps(row),
        }
