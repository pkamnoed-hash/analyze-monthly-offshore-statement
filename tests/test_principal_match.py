"""V5.0 B5/B10 -- principal linking Save -> FCD -> Alpaca (synthetic data)."""

import pandas as pd

from core import principal_match as pm


def _bank(rows):
    return pd.DataFrame([{"id": i + 1, "account": a, "direction": d, "trade_date": pd.Timestamp(t),
                          "amount": amt, "channel": ch} for i, (a, d, t, amt, ch) in enumerate(rows)])


def _cash(rows):
    return pd.DataFrame([{"id": i + 1, "kind": k, "trade_date": pd.Timestamp(t), "amount_usd": amt}
                         for i, (k, t, amt) in enumerate(rows)])


def test_fcd_out_links_to_same_usd_deposit_one_to_one():
    bank = _bank([("fcd", "out", "2025-01-02", 30.0, "DIME"), ("fcd", "out", "2025-01-02", 30.0, "DIME")])
    cash = _cash([("deposit", "2025-01-01", 30.0), ("deposit", "2025-01-02", 30.0), ("deposit", "2025-01-02", 30.0)])
    res = pm.match_principal(bank, cash)
    links = res["links"]
    assert len(links) == 2 and set(links["stage"]) == {"A"}
    assert links["to_id"].nunique() == 2  # never the same deposit twice
    assert list(res["unmatched"]["side"]) == ["alpaca_deposit"]


def test_several_thb_transfers_same_day_pair_by_rate():
    # handbook-style day: three Save outs, three Alpaca deposits, rate ~36.65
    bank = _bank([("save", "out", "2024-04-01", 69999.67, "KKAPI"),
                  ("save", "out", "2024-04-01", 9999.79, "KKAPI"),
                  ("save", "out", "2024-04-01", 19999.86, "KKAPI")])
    cash = _cash([("deposit", "2024-04-01", 1909.95), ("deposit", "2024-04-01", 272.92),
                  ("deposit", "2024-04-01", 545.55)])
    links = pm.match_principal(bank, cash)["links"].set_index("from_amount")
    assert links.loc[69999.67, "to_amount"] == 1909.95
    assert links.loc[9999.79, "to_amount"] == 272.92
    assert links.loc[19999.86, "to_amount"] == 545.55
    assert links["fx_rate"].between(36.6, 36.7).all()


def test_save_to_fcd_then_fcd_to_alpaca_chain():
    bank = _bank([("save", "out", "2026-02-02", 19999.92, "DIME"), ("fcd", "in", "2026-02-02", 631.51, "DIME"),
                  ("fcd", "out", "2026-02-03", 631.51, "DIME")])
    cash = _cash([("deposit", "2026-02-02", 631.51)])
    res = pm.match_principal(bank, cash)
    links = res["links"]
    assert set(zip(links.from_side, links.to_side)) == {("fcd_out", "alpaca_deposit"), ("save_out", "fcd_in")}
    assert res["unmatched"].empty


def test_out_of_band_rate_or_date_stays_unmatched():
    bank = _bank([("save", "out", "2024-01-09", 1632.75, "KKAPI"),   # 40.8 THB/USD -> outside band
                  ("save", "out", "2024-01-20", 1400.00, "KKAPI")])  # 12 days away
    cash = _cash([("deposit", "2024-01-08", 40.0)])
    res = pm.match_principal(bank, cash)
    assert res["links"].empty and len(res["unmatched"]) == 3


def test_alpaca_withdrawal_links_to_fcd_in_and_interest_ignored():
    bank = _bank([("fcd", "in", "2024-06-03", 480.0, "DIME"), ("fcd", "in", "2024-06-30", 0.12, "DD4400")])
    cash = _cash([("withdrawal", "2024-06-02", -480.0)])
    res = pm.match_principal(bank, cash)
    assert len(res["links"]) == 1 and res["links"].iloc[0]["from_side"] == "alpaca_withdrawal"
    assert res["unmatched"].empty  # bank interest is not a principal movement
