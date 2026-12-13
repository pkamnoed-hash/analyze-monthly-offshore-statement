"""V5.0 B6/B9/B10 -- source lots, FX rates, review resolutions (synthetic data)."""

import sqlite3

import pandas as pd

from core import db, fx_rates
from core import tax_ledger as tl


def _trades(rows):
    df = pd.DataFrame(rows, columns=["id", "Trade Date", "Entry Type", "Side", "Symbol", "Quantity", "Price",
                                     "Amount", "Commission"])
    df["Trade Date"] = pd.to_datetime(df["Trade Date"])
    df["Month"] = df["Trade Date"].dt.to_period("M").dt.to_timestamp()
    return df


TRADES = _trades([
    (1, "2024-01-05", "Trade Entry", "buy", "AAA", 500, 15.0, -7500.0, 0.0),
    (2, "2024-02-05", "Trade Entry", "buy", "AAA", 500, 10.0, -5000.0, 0.0),
    (3, "2024-03-05", "Trade Entry", "sell", "AAA", -600, 20.0, 12000.0, 0.0),   # handbook 4.2: +3,500
    (4, "2024-04-05", "Trade Entry", "sell", "AAA", -100, 5.0, 500.0, 0.0),      # -500 loss
    # seed-style option row: price per share, amount per contract -- must be ignored here
    (5, "2024-05-01", "Trade Entry", "buy", "ONDS260130P00012000", 1, 0.79, -79.0, None),
])
DIVS = pd.DataFrame({"id": [10, 11, 12], "Trade Date": pd.to_datetime(["2023-12-15", "2024-06-15", "2024-06-30"]),
                     "Symbol": ["AAA", "AAA", None], "Entry Type": ["Dividend", "Dividend", "Interest"],
                     "Net Amt": [8.5, 17.0, 1.2], "gross_amount": [10.0, 20.0, 1.2], "withholding_tax": [1.5, 3.0, 0.0]})
CASH = pd.DataFrame({"id": [1, 2, 3], "trade_date": pd.to_datetime(["2023-12-01", "2024-01-02", "2024-07-01"]),
                     "kind": ["deposit", "deposit", "withdrawal"], "amount_usd": [100.0, 13000.0, -50.0],
                     "ref_code": ["STKSWI1", "STKSWI2", "STKSWO1"], "description": ["", "", ""]})
TYPES = pd.DataFrame({"Symbol": ["AAA"], "Allocation Type": ["Dividend"]})


def _lots(**kw):
    return tl.build_source_lots(TRADES, DIVS, CASH, TYPES, **kw).set_index("lot_id")


def test_gain_and_loss_are_separate_per_sell_with_buy_trail():
    lots = _lots()
    assert lots.loc["G-3", "kind"] == "gain" and lots.loc["G-3", "amount_usd"] == 3500.0
    assert lots.loc["G-3", "origin"] == "sell #3 <- buy #1,#2"
    assert lots.loc["G-4", "kind"] == "loss" and lots.loc["G-4", "amount_usd"] == -500.0
    assert not lots.loc["G-4", "allocatable"] and not lots.loc["G-4", "taxable_on_remit"]
    assert lots.loc["G-3", "port"] == "Dividend"


def test_option_rows_in_trades_are_not_stock_lots():
    lots = _lots()
    assert not lots["symbol"].fillna("").str.startswith("ONDS").any()


def test_pre_2024_income_flagged_and_principal_never_taxable():
    lots = _lots()
    assert lots.loc["D-10", "arose_before_2024"] and not lots.loc["D-10", "taxable_on_remit"]
    assert lots.loc["D-11", "taxable_on_remit"] and lots.loc["D-11", "gross_usd"] == 20.0
    assert lots.loc["D-11", "wht_usd"] == 3.0 and lots.loc["D-11", "amount_usd"] == 17.0
    assert lots.loc["I-12", "port"] == "Cash"
    assert not lots.loc["P-2", "taxable_on_remit"] and lots.loc["P-2", "allocatable"]
    assert "P-3" not in lots.index  # a withdrawal is money out, not a lot


def test_principal_evidence_from_links_and_user_decisions():
    links = pd.DataFrame([{"to_side": "alpaca_deposit", "to_id": 2, "from_side": "fcd_out", "from_id": 7}])
    res = pd.DataFrame([{"item_side": "alpaca_deposit", "item_id": 1, "resolution": "principal"}])
    lots = _lots(principal_links=links, resolutions=res)
    assert lots.loc["P-2", "evidence"] == "bank_linked:fcd_out#7"
    assert lots.loc["P-1", "evidence"] == "user:principal"
    assert _lots().loc["P-1", "evidence"] == "unproven"


def test_balance_check_lots_equal_cash_plus_open_cost():
    lots = tl.build_source_lots(TRADES[TRADES["id"] != 5], DIVS, CASH, TYPES)
    # cash: 100 + 13000 - 7500 - 5000 + 12000 + 500 + 8.5 + 17 + 1.2 - 50 = 13076.7
    # open: 300 shares of the 10.0 lot = 3000
    chk = tl.lot_balance_check(lots, TRADES[TRADES["id"] != 5], CASH, "2024-12-31", ending_cash=13076.7)
    assert chk["open_cost"] == 3000.0 and chk["difference"] == 0.0


def test_fx_rate_on_falls_back_to_last_published_day():
    rates = pd.DataFrame({"rate_date": pd.to_datetime(["2024-04-04", "2024-04-05"]), "rate": [36.66, 36.76]})
    assert fx_rates.rate_on(rates, "2024-04-07") == (36.76, pd.Timestamp("2024-04-05"))  # Sunday
    assert fx_rates.rate_on(rates, "2024-04-30") == (None, None)  # gap too long: no guess
    assert fx_rates.to_thb(100, rates, "2024-04-04") == 3666.0


def test_fx_rows_and_db_roundtrip():
    rows = fx_rates.rows_from_frankfurter([{"date": "2024-04-01", "base": "USD", "quote": "THB", "rate": 36.359}])
    conn = sqlite3.connect(":memory:")
    db.init_db(conn=conn)
    db.upsert_fx_rates(rows, conn=conn)
    db.upsert_fx_rates([{**rows[0], "rate": 36.4}], conn=conn)  # revision replaces, not duplicates
    df = db.fetch_fx_rates(conn=conn)
    assert len(df) == 1 and df.iloc[0]["rate"] == 36.4 and df.iloc[0]["source"] == "frankfurter-bot"


def test_review_resolution_upsert_and_clear():
    conn = sqlite3.connect(":memory:")
    db.init_db(conn=conn)
    db.set_review_resolution("alpaca_deposit", 5, "awaiting_docs", conn=conn)
    db.set_review_resolution("alpaca_deposit", 5, "principal", note="slip found", conn=conn)
    df = db.fetch_review_resolutions(conn=conn)
    assert len(df) == 1 and df.iloc[0]["resolution"] == "principal"
    db.clear_review_resolution("alpaca_deposit", 5, conn=conn)
    assert db.fetch_review_resolutions(conn=conn).empty
