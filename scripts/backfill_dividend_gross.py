"""V5.0 step B1 -- fill dividends.gross_amount / withholding_tax for rows saved
before V5.0 (net only), using the official xlsx Income sheet.

Dry run by default: prints what would change and a check against the xlsx
Summary sheet, writes nothing. Add --apply to write. Only rows whose
gross_amount is still NULL are ever touched.

Usage (from the project folder):
    .venv_dashboard\\Scripts\\python.exe scripts\\backfill_dividend_gross.py
    .venv_dashboard\\Scripts\\python.exe scripts\\backfill_dividend_gross.py --apply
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
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = parser.parse_args()

    with open(args.secrets, "rb") as f:
        secrets = tomllib.load(f)
    os.environ["TURSO_DATABASE_URL"] = secrets["TURSO_DATABASE_URL"]
    os.environ["TURSO_AUTH_TOKEN"] = secrets["TURSO_AUTH_TOKEN"]
    env_label = secrets.get("APP_ENV", "prod")
    print(f"Database: {urlparse(secrets['TURSO_DATABASE_URL']).hostname} (APP_ENV = {env_label})")

    import pandas as pd

    from core import db, tax_ledger  # noqa: E402  (needs the env bridge above first)

    xls = pd.ExcelFile(XLSX_PATH)
    income = pd.read_excel(xls, "Income")
    income["Trade Date"] = pd.to_datetime(income["Trade Date"], format="%m/%d/%Y", errors="coerce")
    summary = pd.read_excel(xls, "Summary")

    conn = db.get_connection()
    try:
        if args.apply:
            db.init_db(conn=conn)  # adds the two columns if missing (idempotent)
        rows = db._read_sql(conn, "SELECT * FROM dividends")
        if "gross_amount" not in rows.columns:  # dry run against a pre-V5.0 table
            rows["gross_amount"] = None
        plan = tax_ledger.plan_dividend_gross_backfill(rows, income)
        updates, unmatched = plan["updates"], plan["unmatched"]

        print(f"dividends rows: {len(rows)} | gross still empty: {int(rows['gross_amount'].isna().sum())}")
        print(f"would fill: {len(updates)} | left empty (no safe match): {len(unmatched)}")
        if not unmatched.empty:
            print(unmatched.groupby(["entry_type", "source"]).size().rename("rows").to_string())

        # Checkpoint: xlsx gross per STATEMENT month (Income's own Month column, which is
        # what the Summary sheet uses -- not the payment date) vs Summary's Dividend ($).
        ref = tax_ledger.gross_withholding_from_income(income)
        div = income[(income["Entry Type"] == tax_ledger.XLSX_DIVIDEND) & income["Symbol"].notna()]
        by_month = div.groupby(div["Month"].astype(str).str[:7])["Net Amt"].sum().round(2)
        summ = summary.set_index("Month")["Dividend ($)"].round(2)
        summ.index = summ.index.astype(str).str[:7]
        diff = (by_month - summ.reindex(by_month.index).fillna(0)).round(2)
        bad = diff[diff.abs() > 0.01]
        print(f"gross vs Summary sheet: {len(by_month)} months, {len(bad)} differ")
        if not bad.empty:
            print(bad.to_string())
        print(f"total gross {ref['gross_amount'].sum():,.2f} | total withholding {ref['withholding_tax'].sum():,.2f}")

        if args.apply:
            changed = db.update_dividend_gross_withholding(updates, conn=conn)
            print(f"APPLIED: {changed} rows updated")
        else:
            print("dry run -- nothing written (add --apply)")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
