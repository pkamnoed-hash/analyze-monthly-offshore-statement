"""Make the dev database's data match production.

Read-only against prod (SELECT / PRAGMA only). For every table that exists in prod,
the dev table's rows are replaced with prod's rows (ids kept, so references between
tables stay valid). Tables that exist only in dev -- e.g. the V5 tax tables -- are not
touched. Afterwards re-run the V5 data steps (see the printed list).

Safety:
* the target must be a secrets file with APP_ENV = "dev", and its host must differ
  from the source host -- prod can never be the target;
* dry run by default (prints row counts for both sides); --apply writes;
* back up dev first:  scripts/backup_turso.py

Usage (from the project folder):
    .venv_dashboard\\Scripts\\python.exe scripts\\sync_prod_to_dev.py
    .venv_dashboard\\Scripts\\python.exe scripts\\sync_prod_to_dev.py --apply
"""

import argparse
import os
import sys
import tomllib
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CHUNK = 100


def _connect(secrets):
    import libsql  # same client core/db.py uses

    return libsql.connect(database=secrets["TURSO_DATABASE_URL"], auth_token=secrets["TURSO_AUTH_TOKEN"])


def _tables(c):
    return [r[0] for r in c.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()]


def _columns(c, table):
    return [r[1] for r in c.execute(f"PRAGMA table_info({table})").fetchall()]


def _parents_first(c, tables):
    """Order tables so every table comes after the tables its foreign keys point to."""
    deps = {t: {r[2] for r in c.execute(f"PRAGMA foreign_key_list({t})").fetchall()} & set(tables) for t in tables}
    order = []
    while deps:
        ready = sorted(t for t, d in deps.items() if not (d - set(order)))
        if not ready:
            raise RuntimeError(f"foreign key cycle among {sorted(deps)}")
        order += ready
        for t in ready:
            del deps[t]
    return order


def _count(c, table):
    return c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", default=os.path.join(ROOT, ".streamlit", "secrets.prod.toml.bak"))
    parser.add_argument("--target", default=os.path.join(ROOT, ".streamlit", "secrets.toml"))
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    src_s = tomllib.load(open(args.source, "rb"))
    dst_s = tomllib.load(open(args.target, "rb"))
    src_host = urlparse(src_s["TURSO_DATABASE_URL"]).hostname
    dst_host = urlparse(dst_s["TURSO_DATABASE_URL"]).hostname
    if dst_s.get("APP_ENV") != "dev" or src_host == dst_host:
        sys.exit(f"refusing: target must be APP_ENV=dev and differ from source ({dst_host})")
    print(f"source (read-only): {src_host}\ntarget (dev):       {dst_host}\n")

    src, dst = _connect(src_s), _connect(dst_s)
    dst_tables = set(_tables(dst))
    plan = []
    print(f"{'table':32} {'prod':>7} {'dev':>7}")
    for t in _tables(src):
        n_src = _count(src, t)
        n_dst = _count(dst, t) if t in dst_tables else None
        print(f"{t:32} {n_src:>7} {'' if n_dst is None else n_dst:>7}{'' if n_src == n_dst else '  <- differs'}")
        plan.append(t)
    only_dev = sorted(dst_tables - set(plan))
    print(f"\ndev-only tables (kept as they are): {', '.join(only_dev) or '-'}")

    if not args.apply:
        print("\ndry run -- nothing written (add --apply; back up dev first)")
        return

    plan = [t for t in plan if t in dst_tables]
    order = _parents_first(dst, plan)
    for t in reversed(order):  # children first, so no foreign key points at a deleted row
        dst.execute(f"DELETE FROM {t}")
    dst.commit()
    for t in order:  # parents first
        cols = [c for c in _columns(src, t) if c in set(_columns(dst, t))]
        rows = src.execute(f"SELECT {','.join(cols)} FROM {t}").fetchall()
        for i in range(0, len(rows), CHUNK):
            chunk = rows[i:i + CHUNK]
            ph = ",".join("(" + ",".join("?" for _ in cols) + ")" for _ in chunk)
            dst.execute(f"INSERT INTO {t} ({','.join(cols)}) VALUES {ph}", [v for r in chunk for v in r])
        dst.commit()
        print(f"{t:32} copied {len(rows):>6}  dev now {_count(dst, t)}")
    print("\nNext (V5 data on dev): backfill_dividend_gross.py --apply · import_cash_movements.py --apply · "
          "import_bank_statements.py --apply · fetch_fx_rates.py --apply")


if __name__ == "__main__":
    main()
