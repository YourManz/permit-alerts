from collections import defaultdict


def build_digest(subscriber: dict, permits: list[dict]) -> str:
    by_city: dict[str, list[dict]] = defaultdict(list)
    for p in permits:
        by_city[p["city"].title()].append(p)

    sections = []
    for city, city_permits in sorted(by_city.items()):
        rows = "\n".join(_permit_row(p) for p in city_permits)
        sections.append(f"""
<h2 style="color:#1a1a1a;border-bottom:2px solid #e5e5e5;padding-bottom:6px">{city}</h2>
<table style="width:100%;border-collapse:collapse;font-size:13px">
  <thead>
    <tr style="background:#f5f5f5;text-align:left">
      <th style="padding:6px 8px">Address</th>
      <th style="padding:6px 8px">Type</th>
      <th style="padding:6px 8px">Value</th>
      <th style="padding:6px 8px">Issued</th>
      <th style="padding:6px 8px">Permit #</th>
    </tr>
  </thead>
  <tbody>
    {rows}
  </tbody>
</table>""")

    body = "\n".join(sections)
    total = len(permits)

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:Arial,sans-serif;max-width:800px;margin:0 auto;padding:20px;color:#333">
  <h1 style="color:#1a1a1a">Your Permit Alert — {total} new permit{"s" if total != 1 else ""}</h1>
  <p style="color:#666">Matching permits issued in your area this week.</p>
  {body}
  <hr style="margin-top:40px;border:none;border-top:1px solid #e5e5e5">
  <p style="font-size:11px;color:#999">
    You're receiving this because you subscribed to Permit Alerts.<br>
    To manage your subscription, visit your billing portal.
  </p>
</body>
</html>"""


def _permit_row(p: dict) -> str:
    value = f"${p['value_cad']:,.0f}" if p.get("value_cad") else "—"
    return f"""<tr style="border-bottom:1px solid #eee">
      <td style="padding:6px 8px">{p.get("address") or "—"}</td>
      <td style="padding:6px 8px">{p.get("permit_type") or "—"}</td>
      <td style="padding:6px 8px">{value}</td>
      <td style="padding:6px 8px">{p.get("issued_date") or "—"}</td>
      <td style="padding:6px 8px;font-size:11px;color:#999">{p.get("permit_id") or "—"}</td>
    </tr>"""
