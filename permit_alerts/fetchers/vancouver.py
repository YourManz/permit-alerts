import json
from datetime import date

import requests

from permit_alerts.fetchers.base import PermitFetcher

# https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/issued-building-permits/records
_ENDPOINT = "https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/issued-building-permits/records"
_PAGE = 100  # Vancouver API max per page


class VancouverFetcher(PermitFetcher):
    city = "vancouver"

    def __init__(self, session: requests.Session | None = None):
        self._session = session or requests.Session()

    def fetch(self, since: date) -> list[dict]:
        results = []
        offset = 0
        since_str = since.isoformat()

        while True:
            params = {
                "where": f"issuedate >= '{since_str}'",
                "limit": _PAGE,
                "offset": offset,
                "order_by": "issuedate DESC",
            }
            resp = self._session.get(_ENDPOINT, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            rows = data.get("results", [])
            if not rows:
                break
            for row in rows:
                results.append(self._normalize(row))
            if len(rows) < _PAGE:
                break
            offset += _PAGE

        return results

    def _normalize(self, row: dict) -> dict:
        geo = row.get("geom") or {}
        return {
            "permit_id": row.get("permitnumber", ""),
            "city": self.city,
            "address": row.get("address", ""),
            "postal_code": (row.get("postalcode") or "").strip(),
            "permit_type": row.get("typeofwork", ""),
            "permit_class": row.get("specificusecategory", ""),
            "status": row.get("permitissuedyear", ""),
            "issued_date": (row.get("issuedate") or "")[:10],
            "description": row.get("projectdescription", ""),
            "contractor": row.get("applicantname", ""),
            "value_cad": _to_float(row.get("projectvalue")),
            "raw_json": json.dumps(row),
        }


def _to_float(val) -> float | None:
    try:
        return float(val)
    except (TypeError, ValueError):
        return None
