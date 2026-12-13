"""V5.0 step B3 -- import the xlsx "Deposits & Withdrawals" sheet into the
cash_movements table (money in/out of the Alpaca account).

Dry run by default (reads the DB, writes nothing). --apply writes; re-running is
a no-op for rows already imported (external_id is unique).

Usage (from the project folder):
    .venv_dashboard\\Scripts\\python.exe scripts\\import_cash_movements.py
    .venv_dashboard\\Scripts\\python.exe scripts\\import_cash_movements.py --apply
    ... --secrets .streamlit\\secrets.prod.toml.bak   (prod; back up first)
"""

import argparse
import os
import sys
import tomllib
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
XLSX_PATH = os.path.join(ROOT, "data", "Offshore_Statements_2023-01_to_2026-09.xlsx")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--secrets", default=os.path.join(ROOT, ".streamlit", "secrets.toml"))
    parser.add_argument("--apply", action="store_true", help="write the rows (default: dry run)")
    args = parser.parse_args()

    with open(args.secrets, "rb") as f:
        secrets = tomllib.load(f)
    os.environ["TURSO_DATABASE_URL"] = secrets["TURSO_DATABASE_URL"]
    os.environ["TURSO_AUTH_TOKEN"] = secrets["TURSO_AUTH_TOKEN"]
    print(f"Database: {urlparse(secrets['TURSO_DATABASE_URL']).hostname} (APP_ENV = {secrets.get('APP_ENV', 'prod')})")

    import pandas as pd

    from core import db, tax_ledger  # noqa: E402  (needs the env bridge above first)

    sheet = pd.read_excel(XLSX_PATH, sheet_name="Deposits & Withdrawals", dtype={"Trade Date": str})
    rows = tax_ledger.cash_movements_from_xlsx(sheet)
    df = pd.DataFrame(rows)
    print(f"sheet rows: {len(sheet)} | parsed: {len(df)} | sheet total {sheet['Net Amt'].sum():,.2f} | parsed total {df['amount_usd'].sum():,.2f}")
    print(df.groupby("kind")["amount_usd"].agg(["count", "sum"]).round(2).to_string())
    dupes = df["external_id"].duplicated().sum()
    print(f"duplicate external_id inside the sheet: {dupes}")

    if args.apply:
        conn = db.get_connection()
        try:
            db.init_db(conn=conn)
            added = db.insert_cash_movements(rows, conn=conn)
            total = len(db.fetch_cash_movements(conn=conn))
        finally:
            conn.close()
        print(f"APPLIED: {added} rows added ({total} in table)")
    else:
        print("dry run -- nothing written (add --apply)")


if __name__ == "__main__":
    main()
