#!/usr/bin/env python3
import argparse
import logging
from datetime import datetime, timezone

import permit_alerts.paths  # load .env first
from permit_alerts.db import get_conn, run_migrations
from permit_alerts.digest import build_digest
from permit_alerts.mailer import send_digest
from permit_alerts.matcher import find_matches

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Send weekly permit digest emails")
    parser.add_argument("--dry-run", action="store_true", help="Build digests but don't send or mark notified")
    args = parser.parse_args()

    run_migrations()
    matches = find_matches()

    if not matches:
        log.info("No unnotified permits matched any active subscribers.")
        return

    sent = 0
    for sub, permits in matches:
        html = build_digest(sub, permits)
        subject = f"Permit Alert — {len(permits)} new permit{'s' if len(permits) != 1 else ''} in your area"

        if args.dry_run:
            log.info("[DRY RUN] Would send %d permits to %s", len(permits), sub["email"])
            continue

        message_id = send_digest(sub["email"], subject, html)
        _mark_notified(permits, sub["id"], message_id)
        log.info("Sent digest to %s (%d permits, msg=%s)", sub["email"], len(permits), message_id)
        sent += 1

    log.info("Done. Sent %d digests.", sent)


def _mark_notified(permits: list[dict], subscriber_id: int, message_id: str | None):
    now = datetime.now(timezone.utc).isoformat()
    permit_ids = [p["id"] for p in permits]
    placeholders = ",".join("?" * len(permit_ids))

    conn = get_conn()
    with conn:
        conn.execute(
            f"UPDATE permits SET notified_at=? WHERE id IN ({placeholders})",
            [now, *permit_ids],
        )
        conn.execute(
            "INSERT INTO digest_log (subscriber_id, sent_at, permit_count, resend_message_id) VALUES (?,?,?,?)",
            (subscriber_id, now, len(permits), message_id),
        )
    conn.close()


if __name__ == "__main__":
    main()
