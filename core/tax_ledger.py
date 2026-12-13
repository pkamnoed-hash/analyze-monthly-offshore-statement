"""V5.0 -- Thai foreign-stock tax ledger (see docs/ROADMAP.md "V5.0").

Pure functions over DataFrames; no Streamlit, no I/O, so everything here is
unit-tested with in-memory data (tests/test_tax_ledger.py). The DB reads/writes
these plans feed live in core/db.py and scripts/.

Slices so far:
- B1: rebuild each dividend's gross amount and US withholding from the xlsx
  Income sheet (rows recorded before V5.0 stored the net amount only).
- B3: classify the xlsx "Deposits & Withdrawals" rows into cash movements.
- B6: source lots (principal / gain / loss / dividend / interest / option / refund)
  and the lot-balance checkpoint (lots = cash + cost of what is still held).
"""

import re

import pandas as pd

XLSX_DIVIDEND = "Dividends"
XLSX_WITHHOLDING = "Div. Adj(NRA Withheld)"
XLSX_INTEREST = "Credit/Margin Interest"

# Net amounts in the DB were rounded sums of the same xlsx rows; anything further
# apart than this is a different record, not float noise.
NET_TOLERANCE = 0.011


def gross_withholding_from_income(income: pd.DataFrame) -> pd.DataFrame:
    """One row per (Trade Date, Symbol) dividend: gross, withholding (positive), net.

    `income` is the xlsx Income sheet with Trade Date already parsed to datetimes.
    Dime! lists a dividend as a gross "Dividends" line plus a negative
    "Div. Adj(NRA Withheld)" line; a symbol/date with no withholding line gets 0.
    """
    cols = ["trade_date", "symbol", "gross_amount", "withholding_tax", "net_amount"]
    df = income[income["Symbol"].notna() & income["Trade Date"].notna()]
    df = df[df["Entry Type"].isin([XLSX_DIVIDEND, XLSX_WITHHOLDING])]
    if df.empty:
        return pd.DataFrame(columns=cols)

    amt = df["Net Amt"].astype(float)
    df = df.assign(
        _gross=amt.where(df["Entry Type"] == XLSX_DIVIDEND, 0.0),
        _wht=(-amt).where(df["Entry Type"] == XLSX_WITHHOLDING, 0.0),
    )
    g = df.groupby(["Trade Date", "Symbol"], as_index=False)[["_gross", "_wht"]].sum()
    out = pd.DataFrame({
        "trade_date": pd.to_datetime(g["Trade Date"]).dt.normalize(),
        "symbol": g["Symbol"].astype(str).str.upper(),
        "gross_amount": g["_gross"].round(2),
        "withholding_tax": g["_wht"].round(2),
    })
    out["net_amount"] = (out["gross_amount"] - out["withholding_tax"]).round(2)
    return out[cols].reset_index(drop=True)


def plan_dividend_gross_backfill(db_dividends: pd.DataFrame, income: pd.DataFrame) -> dict:
    """Decide which stored dividends can get gross/withholding filled in.

    `db_dividends` = raw rows of the dividends table (id, trade_date, symbol,
    entry_type, net_amount, gross_amount, ...). Only rows whose gross_amount is
    still NULL are considered.

    - Dividend rows: matched to the xlsx on (date, symbol) AND net within
      NET_TOLERANCE. Matched -> update; otherwise listed as unmatched (left NULL,
      never guessed -- a flat 15% is wrong for e.g. Capital Distributions).
    - Interest rows: the xlsx has no withholding on interest, so gross = net, wht = 0.
    - Anything else (Capital Distribution) is listed as unmatched.

    Returns {"updates": [(id, gross, wht)], "unmatched": DataFrame of skipped rows}.
    """
    rows = db_dividends.copy()
    if "gross_amount" in rows.columns:
        rows = rows[rows["gross_amount"].isna()]
    if rows.empty:
        return {"updates": [], "unmatched": rows}

    rows["k_date"] = pd.to_datetime(rows["trade_date"]).dt.normalize()
    rows["k_sym"] = rows["symbol"].fillna("").astype(str).str.upper()
    ref = gross_withholding_from_income(income)
    ref_by_key = {(r.trade_date, r.symbol): r for r in ref.itertuples(index=False)}

    updates, unmatched_ids = [], []
    for r in rows.itertuples(index=False):
        if r.entry_type == "Interest":
            updates.append((int(r.id), round(float(r.net_amount), 2), 0.0))
            continue
        hit = ref_by_key.get((r.k_date, r.k_sym)) if r.entry_type == "Dividend" else None
        if hit is not None and abs(hit.net_amount - float(r.net_amount)) <= NET_TOLERANCE:
            updates.append((int(r.id), float(hit.gross_amount), float(hit.withholding_tax)))
        else:
            unmatched_ids.append(r.id)

    unmatched = rows[rows["id"].isin(unmatched_ids)].drop(columns=["k_date", "k_sym"])
    return {"updates": updates, "unmatched": unmatched.reset_index(drop=True)}


# --- B3: Alpaca cash movements -------------------------------------------------------

_UUID = re.compile(r"ID:\s*([0-9a-fA-F-]{36})")
_REF = re.compile(r"\b(STKSW[IO])(\d+)")


def classify_cash_movement(description: str, amount: float) -> tuple[str, str | None]:
    """(kind, ref_code) for one Deposits & Withdrawals row.

    STKSWI = money switched in from the Dime! wallet (a deposit), STKSWO = switched
    out (a withdrawal) -- the only rows that move principal. An NRA withholding refund
    is 'wht_refund'; a price-improvement credit is 'credit'; anything unrecognised is
    'other' so it shows up for review instead of silently counting as principal.
    """
    text = str(description or "")
    m = _REF.search(text)
    if m:
        return ("deposit" if m.group(1) == "STKSWI" else "withdrawal"), m.group(1) + m.group(2)
    low = text.lower()
    if "withholding refund" in low:
        return "wht_refund", None
    if "credit" in low:
        return "credit", None
    return "other", None


def cash_movements_from_xlsx(sheet: pd.DataFrame) -> list[dict]:
    """Rows for db.insert_cash_movements from the xlsx "Deposits & Withdrawals" sheet
    (columns Month, Trade Date, Entry Type, Description, Net Amt, Account No; Trade
    Date as m/d/Y text or datetimes). Only the last 4 digits of the account number
    are kept. external_id = the statement's own "ID: <uuid>" when present, else
    date|description|amount (stable across re-imports)."""
    df = sheet.copy()
    raw = df["Trade Date"]
    df["_date"] = pd.to_datetime(raw, format="%m/%d/%Y", errors="coerce") if raw.dtype == object \
        else pd.to_datetime(raw, errors="coerce")
    out = []
    for _, r in df.iterrows():
        if pd.isna(r["_date"]) or pd.isna(r["Net Amt"]):
            continue
        desc = str(r["Description"]) if pd.notna(r["Description"]) else ""
        amount = round(float(r["Net Amt"]), 2)
        kind, ref = classify_cash_movement(desc, amount)
        m = _UUID.search(desc)
        ext = m.group(1).lower() if m else f"{r['_date']:%Y-%m-%d}|{desc}|{amount:.2f}"
        acct = re.sub(r"\D", "", str(r.get("Account No", "") or ""))
        out.append({
            "trade_date": f"{r['_date']:%Y-%m-%d}", "kind": kind, "amount_usd": amount,
            "ref_code": ref, "external_id": ext, "description": desc,
            "account_last4": acct[-4:] or None,
            "statement_month": str(r["Month"])[:7] if pd.notna(r.get("Month")) else None,
            "evidence_path": None, "source": "xlsx",
        })
    return out


# ---------------------------------------------------------------------------
# B6 -- source lots ("ก้อนเงิน"): every pool of money inside the Alpaca account,
# tagged with what it is, when it arose, and which port it belongs to.
# ---------------------------------------------------------------------------

REMITTANCE_RULE_START = pd.Timestamp("2024-01-01")  # ป.161/162: income arising from 1 Jan 2567

LOT_COLUMNS = [
    "lot_id", "kind", "date", "tax_year", "arose_before_2024", "taxable_on_remit", "allocatable",
    "amount_usd", "gross_usd", "wht_usd", "symbol", "port", "origin", "evidence",
]

# Taxable when remitted (if they arose from 2024). wht_refund is NOT here (V5.1): it is
# US tax handed back, so it lowers the DTA credit (core/tax_year.py) instead of being
# income; capital_distribution is a return of capital.
INCOME_KINDS = {"gain", "dividend", "interest", "option_gain", "credit"}
NEGATIVE_KINDS = {"loss", "option_loss"}
OPTION_PORT = "Option"


def _evidence_by_deposit(principal_links, resolutions) -> dict:
    ev = {}
    if principal_links is not None and not principal_links.empty:
        for _, l in principal_links[principal_links["to_side"] == "alpaca_deposit"].iterrows():
            ev[int(l["to_id"])] = f"bank_linked:{l['from_side']}#{int(l['from_id'])}"
    if resolutions is not None and not resolutions.empty:
        for _, r in resolutions[resolutions["item_side"] == "alpaca_deposit"].iterrows():
            ev.setdefault(int(r["item_id"]), f"user:{r['resolution']}")
    return ev


def stock_trades_for_tax(trades: pd.DataFrame) -> pd.DataFrame:
    """Trades as the tax ledger sees them:
    * option contracts (OCC symbols) are dropped -- the seed import left them in
      `trades` with Price per share but Amount per contract (x100), and they are
      tracked properly in option_trades (core/option_pl.py);
    * each Trade Entry is priced at its actual cash Amount / Quantity, so lot cost
      and proceeds are exactly the dollars that moved (no rounding gaps)."""
    from core.options import parse_option_symbol

    t = trades[~trades["Symbol"].map(lambda s: isinstance(s, str) and parse_option_symbol(s) is not None)].copy()
    te = (t["Entry Type"] == "Trade Entry") & t["Amount"].notna() & (t["Quantity"].abs() > 0)
    t.loc[te, "Price"] = t.loc[te, "Amount"].abs() / t.loc[te, "Quantity"].abs()
    return t


def build_source_lots(trades, dividends, cash, symbol_types=None, option_trades=None,
                      principal_links=None, resolutions=None, as_of=None) -> pd.DataFrame:
    """One row per lot. amount_usd is the cash effect (signed: a loss is negative);
    gross_usd/wht_usd only for dividends. Gains/losses are per SELL transaction (Thai
    rule: no offsetting across transactions), the buy lots behind each sell in `origin`.
    Withdrawals are not lots -- they are money out, allocated against lots in B7."""
    from core.calculations import compute_fifo_lot_matches
    from core.option_pl import match_round_trips

    ports = {}
    if symbol_types is not None and not symbol_types.empty:
        ports = dict(zip(symbol_types["Symbol"], symbol_types["Allocation Type"]))
    rows = []

    def add(lot_id, kind, date, amount, symbol=None, port=None, origin=None, evidence=None, gross=None, wht=None):
        date = pd.Timestamp(date)
        before = date < REMITTANCE_RULE_START
        rows.append({
            "lot_id": lot_id, "kind": kind, "date": date, "tax_year": date.year,
            "arose_before_2024": before,
            "taxable_on_remit": kind in INCOME_KINDS and not before,
            "allocatable": kind not in NEGATIVE_KINDS and amount > 0,
            "amount_usd": float(amount), "gross_usd": gross, "wht_usd": wht,
            "symbol": symbol, "port": port, "origin": origin, "evidence": evidence,
        })

    evidence = _evidence_by_deposit(principal_links, resolutions)
    for _, r in cash.iterrows():
        cid = int(r["id"])
        if r["kind"] == "deposit":
            add(f"P-{cid}", "principal", r["trade_date"], r["amount_usd"],
                origin=r.get("ref_code"), evidence=evidence.get(cid, "unproven"))
        elif r["kind"] in ("wht_refund", "credit"):
            add(f"{'R' if r['kind'] == 'wht_refund' else 'C'}-{cid}", r["kind"], r["trade_date"], r["amount_usd"],
                origin=r.get("description"))

    matches = compute_fifo_lot_matches(stock_trades_for_tax(trades))
    if not matches.empty:
        m = matches.copy()
        m["_key"] = m["Sell Id"].map(lambda v: f"{int(v)}" if pd.notna(v) else None)
        m["_key"] = m["_key"].fillna(m["Symbol"] + "@" + m["Sell Date"].astype(str).str[:10])
        for key, g in m.groupby("_key", sort=False):
            pl = round(float(g["Realized P/L"].sum()), 6)
            if abs(pl) < 1e-9:
                continue
            sym = g["Symbol"].iloc[0]
            buys = ",".join(f"#{int(b)}" if pd.notna(b) else "none" for b in g["Buy Id"])
            add(f"G-{key}", "gain" if pl > 0 else "loss", g["Sell Date"].iloc[0], pl, symbol=sym,
                port=ports.get(sym, "Others"), origin=f"sell #{key} <- buy {buys}")

    for _, d in dividends.iterrows():
        et = d["Entry Type"]
        kind = {"Dividend": "dividend", "Interest": "interest"}.get(et, "capital_distribution")
        sym = d.get("Symbol")
        add(f"{'D' if kind == 'dividend' else 'I' if kind == 'interest' else 'K'}-{int(d['id'])}", kind,
            d["Trade Date"], d["Net Amt"], symbol=sym,
            port=("Cash" if kind == "interest" else ports.get(sym, "Others")),
            gross=d.get("gross_amount") if pd.notna(d.get("gross_amount")) else None,
            wht=d.get("withholding_tax") if pd.notna(d.get("withholding_tax")) else None)

    if option_trades is not None and not option_trades.empty:
        res = match_round_trips(option_trades, as_of=as_of)
        for r in res["closed"]:
            add(f"O-{r['open_id']}-{r['close_id']}", "option_gain" if r["pl"] > 0 else "option_loss",
                r["closed"], r["pl"], symbol=r["symbol"], port=OPTION_PORT, origin=f"open #{r['open_id']}")
        for r in res["expired"]:
            add(f"O-{r['open_id']}-exp", "option_gain" if r["pl"] > 0 else "option_loss",
                r["expiration_date"], r["pl"], symbol=r["symbol"], port=OPTION_PORT,
                origin=f"open #{r['open_id']} expired")

    df = pd.DataFrame(rows, columns=LOT_COLUMNS)
    df = df[df["amount_usd"] != 0]
    return df.sort_values(["date", "lot_id"]).reset_index(drop=True)


def lot_balance_check(lots, trades, cash, as_of, ending_cash, other_fees=0.0, include_options=True,
                      option_trades=None) -> dict:
    """Checkpoint: every lot up to `as_of`, minus money already taken out (withdrawals)
    and non-commission fees, must equal the account's cash plus the cost of shares still
    held. `other_fees` = statement fees that are not trade commissions (REG/TAF, ...),
    as a positive number. Options still open at `as_of` count at the premium paid."""
    from core.calculations import compute_current_positions
    from core.option_pl import match_round_trips

    cut = pd.Timestamp(as_of)
    l = lots[lots["date"] <= cut]
    if not include_options:
        l = l[~l["kind"].isin(["option_gain", "option_loss"])]
    withdrawals = float(cash[(cash["kind"] == "withdrawal") & (cash["trade_date"] <= cut)]["amount_usd"].sum())
    open_cost = float(compute_current_positions(stock_trades_for_tax(trades[trades["Trade Date"] <= cut]))["Cost Basis"].sum())
    if include_options and option_trades is not None and not option_trades.empty:
        res = match_round_trips(option_trades[option_trades["trade_date"] <= cut], as_of=cut)
        open_cost += float(sum(-r["open_amount"] for r in res["open"]))
    lots_total = float(l["amount_usd"].sum())
    left = lots_total + withdrawals - other_fees
    right = ending_cash + open_cost
    return {"lots_total": round(lots_total, 2), "withdrawals": round(withdrawals, 2),
            "other_fees": round(other_fees, 2), "ending_cash": round(ending_cash, 2),
            "open_cost": round(open_cost, 2), "difference": round(left - right, 2),
            "by_kind": l.groupby("kind")["amount_usd"].sum().round(2).to_dict()}
