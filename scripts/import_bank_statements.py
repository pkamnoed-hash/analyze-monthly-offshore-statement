"""V5.0 step B4 -- import KKP bank statement PDFs (Save / FCD / Nern) into bank_movements.

Reads the password-free copies in each account folder's ``_unlocked`` subfolder (the
user unlocks them; this script never handles the PDF password). evidence_path points
at the original PDF, relative to the Dropbox root. Only statement files are read
(DEP002_* and KKP_STATEMENT_*); account forms / card images are skipped.

Dry run by default. --apply writes; re-running adds nothing for lines already stored,
and lines that appear in two overlapping statements are stored once.

Output is PII-free: no names/addresses, account last-4 only.

Usage (from the project folder):
    .venv_dashboard\\Scripts\\python.exe scripts\\import_bank_statements.py
    .venv_dashboard\\Scripts\\python.exe scripts\\import_bank_statements.py --apply
    ... --secrets .streamlit\\secrets.prod.toml.bak   (prod; back up first)
"""

import argparse
import glob
import os
import re
import sys
import tomllib
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DEFAULT_DROPBOX = os.path.join(os.path.expanduser("~"), "Dropbox", "Dime (Tax)")
FOLDER = re.compile(r"^(Save|FCD|Nern)-(\d{4})$")


def find_statements(root: str):
    """Yield (account, folder_last4, unlocked_path, evidence_rel_path)."""
    for unlocked in glob.glob(os.path.join(root, "**", "_unlocked"), recursive=True):
        folder = os.path.basename(os.path.dirname(unlocked))
        m = FOLDER.match(folder)
        if not m:
            continue
        for path in sorted(glob.glob(os.path.join(unlocked, "*.pdf"))):
            name = os.path.basename(path)
            if not name.startswith(("DEP002_", "KKP_STATEMENT_")):
                continue
            rel = os.path.relpath(os.path.join(os.path.dirname(unlocked), name), root).replace("\\", "/")
            yield m.group(1).lower(), m.group(2), path, rel


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--secrets", default=os.path.join(ROOT, ".streamlit", "secrets.toml"))
    parser.add_argument("--root", default=DEFAULT_DROPBOX, help="Dropbox 'Dime (Tax)' folder")
    parser.add_argument("--apply", action="store_true", help="write the rows (default: dry run)")
    args = parser.parse_args()

    from pypdf import PdfReader

    from core import bank_statement

    all_rows, problems = [], 0
    for account, folder_last4, path, rel in find_statements(args.root):
        text = "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
        parsed = bank_statement.parse_statement_text(text)
        rows = bank_statement.to_bank_movement_rows(parsed, account, rel)
        ok = parsed["check_ok"] and parsed["account_last4"] == folder_last4
        problems += not ok
        n_in = sum(r["direction"] == "in" for r in rows)
        print(f"{'OK ' if ok else 'BAD'} {account:4} ••{parsed['account_last4']} {parsed['currency']} "
              f"{parsed['period_start']}..{parsed['period_end']} lines {len(rows):3} (in {n_in}, out {len(rows) - n_in}) "
              f"open {parsed['opening']:,.2f} close {parsed['closing'] or 0:,.2f} diff {parsed['check_diff']} "
              f"unparsed {len(parsed['unparsed'])}  {os.path.basename(rel)[:32]}")
        for u in parsed["unparsed"][:5]:
            print(f"      unparsed: {re.sub(r'[0-9]{6,}', '#', u)[:90]}")
        all_rows.extend(rows)

    unique = {r["external_id"]: r for r in all_rows}
    print(f"\nfiles with problems: {problems} | lines read: {len(all_rows)} | unique lines: {len(unique)}")
    by = {}
    for r in unique.values():
        k = (r["account"], r["currency"], r["direction"])
        c, s = by.get(k, (0, 0.0))
        by[k] = (c + 1, s + r["amount"])
    for k in sorted(by):
        print(f"  {k[0]:4} {k[1]} {k[2]:3}: {by[k][0]:4} lines  {by[k][1]:>14,.2f}")

    if args.apply:
        if problems:
            print("NOT APPLIED -- fix the files marked BAD first")
            return
        with open(args.secrets, "rb") as f:
            secrets = tomllib.load(f)
        os.environ["TURSO_DATABASE_URL"] = secrets["TURSO_DATABASE_URL"]
        os.environ["TURSO_AUTH_TOKEN"] = secrets["TURSO_AUTH_TOKEN"]
        print(f"Database: {urlparse(secrets['TURSO_DATABASE_URL']).hostname} (APP_ENV = {secrets.get('APP_ENV', 'prod')})")
        from core import db

        conn = db.get_connection()
        try:
            db.init_db(conn=conn)
            added = db.insert_bank_movements(list(unique.values()), conn=conn)
            total = len(db.fetch_bank_movements(conn=conn))
        finally:
            conn.close()
        print(f"APPLIED: {added} rows added ({total} in table)")
    else:
        print("dry run -- nothing written (add --apply)")


if __name__ == "__main__":
    main()
