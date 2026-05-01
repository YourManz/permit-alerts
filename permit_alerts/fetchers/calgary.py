import json
from datetime import date

import requests

from permit_alerts.fetchers.base import PermitFetcher
from permit_alerts.paths import socrata_app_token

# https://data.calgary.ca/resource/c2es-76ed.json
_ENDPOINT = "https://data.calgary.ca/resource/c2es-76ed.json"
_PAGE = 1000


class CalgaryFetcher(PermitFetcher):
    city = "calgary"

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
                "$where": f"issueddate >= '{since_str}'",
                "$limit": _PAGE,
                "$offset": offset,
                "$order": "issueddate DESC",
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
            "permit_id": row.get("permitnum", ""),
            "city": self.city,
            "address": row.get("originaladd", ""),
            "postal_code": (row.get("originalcity") or "").strip(),
            "permit_type": row.get("workclassgroup", ""),
            "permit_class": row.get("landuse", ""),
            "status": row.get("statuscurrent", ""),
            "issued_date": (row.get("issueddate") or "")[:10],
            "description": row.get("description", ""),
            "contractor": row.get("contractorname", ""),
            "value_cad": _to_float(row.get("estprojectcost")),
            "raw_json": json.dumps(row),
        }


def _to_float(val) -> float | None:
    try:
        return float(val)
    except (TypeError, ValueError):
        return None
