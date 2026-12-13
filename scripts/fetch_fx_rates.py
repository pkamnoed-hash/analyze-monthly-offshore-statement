"""V5.0 B9 -- download USD->THB daily rates (Frankfurter / Bank of Thailand dataset)
into fx_rates. Dry run by default; --apply writes. Re-running refreshes the same days.

Usage (from the project folder):
    .venv_dashboard\\Scripts\\python.exe scripts\\fetch_fx_rates.py --start 2023-01-01
    .venv_dashboard\\Scripts\\python.exe scripts\\fetch_fx_rates.py --start 2023-01-01 --apply
"""

import argparse
import datetime as dt
import json
import os
import sys
import tomllib
import urllib.request
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--secrets", default=os.path.join(ROOT, ".streamlit", "secrets.toml"))
    parser.add_argument("--start", default="2023-01-01")
    parser.add_argument("--end", default=dt.date.today().isoformat())
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    from core import fx_rates

    url = fx_rates.FRANKFURTER_URL.format(start=args.start, end=args.end)
    req = urllib.request.Request(url, headers={"User-Agent": "portfolio-tax-tool/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        rows = fx_rates.rows_from_frankfurter(json.load(resp))
    if not rows:
        print("no rates returned")
        return
    rates = [r["rate"] for r in rows]
    print(f"{len(rows)} days {rows[0]['rate_date']}..{rows[-1]['rate_date']} | min {min(rates):.4f} max {max(rates):.4f}")

    if args.apply:
        with open(args.secrets, "rb") as f:
            secrets = tomllib.load(f)
        os.environ["TURSO_DATABASE_URL"] = secrets["TURSO_DATABASE_URL"]
        os.environ["TURSO_AUTH_TOKEN"] = secrets["TURSO_AUTH_TOKEN"]
        print(f"Database: {urlparse(secrets['TURSO_DATABASE_URL']).hostname} (APP_ENV = {secrets.get('APP_ENV', 'prod')})")
        from core import db

        conn = db.get_connection()
        try:
            db.init_db(conn=conn)
            db.upsert_fx_rates(rows, conn=conn)
            total = len(db.fetch_fx_rates(conn=conn))
        finally:
            conn.close()
        print(f"APPLIED: {len(rows)} days written ({total} USD/THB rows in table)")
    else:
        print("dry run -- nothing written (add --apply)")


if __name__ == "__main__":
    main()
