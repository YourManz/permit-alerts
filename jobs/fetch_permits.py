#!/usr/bin/env python3
import argparse
import logging
from datetime import date

import permit_alerts.paths  # load .env first
from permit_alerts.db import run_migrations
from permit_alerts.ingest import run_ingest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def main():
    parser = argparse.ArgumentParser(description="Fetch new building permits")
    parser.add_argument("--city", nargs="+", help="Cities to fetch (default: all)")
    parser.add_argument("--since", type=date.fromisoformat, help="Fetch permits since YYYY-MM-DD")
    args = parser.parse_args()

    run_migrations()
    counts = run_ingest(cities=args.city, since=args.since)

    for city, count in counts.items():
        print(f"{city}: {count} new permits inserted")


if __name__ == "__main__":
    main()
