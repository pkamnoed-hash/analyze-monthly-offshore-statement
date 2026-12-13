"""V5.0 B5/B10 -- link principal money across Save (THB) -> FCD (USD) -> Alpaca.

Pure function over the bank_movements and cash_movements frames. Deterministic, so
nothing is stored: links are recomputed from the evidence each time.

Stage A (same currency, USD):
    FCD out      -> Alpaca deposit     exact amount, dates within +-2 days
    Alpaca withdrawal -> FCD in        exact amount, dates within +-2 days
Stage B (THB -> USD through Dime's FX):
    Save out     -> FCD in  or  an Alpaca deposit not already explained by stage A
    implied rate THB/USD inside FX_BAND, dates within +-2 days.

Several transfers on one day are paired by the closest date first, then by the implied
rate closest to that window's median -- correct pairs on one day share almost the same
rate, wrong pairs land far outside the band. Each pair is one-to-one. Whatever is left
is returned as "unmatched" for the user to review (usually a missing statement month).
"""

from __future__ import annotations

import pandas as pd

USD_TOLERANCE = 0.005
DAY_WINDOW = 2
FX_BAND = (29.0, 39.0)

LINK_COLUMNS = ["stage", "from_side", "from_id", "from_date", "from_amount", "from_currency",
                "to_side", "to_id", "to_date", "to_amount", "to_currency", "day_diff", "fx_rate",
                "confidence"]


def _items(df: pd.DataFrame, side: str, amount_col: str, currency: str) -> list[dict]:
    return [{"side": side, "id": int(r["id"]), "date": pd.Timestamp(r["trade_date"]),
             "amount": abs(float(r[amount_col])), "currency": currency}
            for _, r in df.iterrows()]


def _pair(sources: list[dict], targets: list[dict], score, stage: str) -> list[dict]:
    """Greedy one-to-one pairing. score(src, tgt) -> sort key tuple, or None if not a candidate."""
    cands = []
    for s in sources:
        for t in targets:
            k = score(s, t)
            if k is not None:
                cands.append((k, s, t))
    src_n, tgt_n = {}, {}
    for _, s, t in cands:
        src_n[id(s)] = src_n.get(id(s), 0) + 1
        tgt_n[id(t)] = tgt_n.get(id(t), 0) + 1
    cands.sort(key=lambda x: x[0])
    used_s, used_t, links = set(), set(), []
    for _, s, t in cands:
        if id(s) in used_s or id(t) in used_t:
            continue
        used_s.add(id(s))
        used_t.add(id(t))
        unique = src_n[id(s)] == 1 and tgt_n[id(t)] == 1
        fx = round(s["amount"] / t["amount"], 4) if s["currency"] != t["currency"] else None
        links.append({
            "stage": stage, "from_side": s["side"], "from_id": s["id"], "from_date": s["date"],
            "from_amount": s["amount"], "from_currency": s["currency"],
            "to_side": t["side"], "to_id": t["id"], "to_date": t["date"], "to_amount": t["amount"],
            "to_currency": t["currency"], "day_diff": (t["date"] - s["date"]).days, "fx_rate": fx,
            "confidence": "unique" if unique else "chosen",
        })
    return links


def _same_usd(s, t):
    dd = abs((t["date"] - s["date"]).days)
    if dd <= DAY_WINDOW and abs(s["amount"] - t["amount"]) < USD_TOLERANCE:
        return (dd,)
    return None


def _fx_scorer(sources, targets):
    rates = {}
    for s in sources:
        for t in targets:
            if abs((t["date"] - s["date"]).days) <= DAY_WINDOW and t["amount"] > 0:
                r = s["amount"] / t["amount"]
                if FX_BAND[0] <= r <= FX_BAND[1]:
                    rates.setdefault(s["date"], []).append(r)

    def score(s, t):
        dd = abs((t["date"] - s["date"]).days)
        if dd > DAY_WINDOW or t["amount"] <= 0:
            return None
        r = s["amount"] / t["amount"]
        if not (FX_BAND[0] <= r <= FX_BAND[1]):
            return None
        ref = pd.Series(rates.get(s["date"], [r])).median()
        return (dd, abs(r - ref))
    return score


def match_principal(bank: pd.DataFrame, cash: pd.DataFrame) -> dict:
    """Returns {"links": DataFrame[LINK_COLUMNS], "unmatched": DataFrame}."""
    bank = bank.copy()
    cash = cash.copy()
    fcd_out = _items(bank[(bank.account == "fcd") & (bank.direction == "out")], "fcd_out", "amount", "USD")
    fcd_in = _items(bank[(bank.account == "fcd") & (bank.direction == "in") & (bank.channel != "DD4400")],
                    "fcd_in", "amount", "USD")
    save_out = _items(bank[(bank.account == "save") & (bank.direction == "out")], "save_out", "amount", "THB")
    deposits = _items(cash[cash.kind == "deposit"], "alpaca_deposit", "amount_usd", "USD")
    withdrawals = _items(cash[cash.kind == "withdrawal"], "alpaca_withdrawal", "amount_usd", "USD")

    links = _pair(fcd_out, deposits, _same_usd, "A")
    links += _pair(withdrawals, fcd_in, _same_usd, "A")
    used = {(l["from_side"], l["from_id"]) for l in links} | {(l["to_side"], l["to_id"]) for l in links}

    usd_targets = [t for t in fcd_in + deposits if (t["side"], t["id"]) not in used]
    links += _pair(save_out, usd_targets, _fx_scorer(save_out, usd_targets), "B")
    used |= {(l["from_side"], l["from_id"]) for l in links} | {(l["to_side"], l["to_id"]) for l in links}

    left = [i for i in fcd_out + fcd_in + save_out + deposits + withdrawals if (i["side"], i["id"]) not in used]
    unmatched = pd.DataFrame(left, columns=["side", "id", "date", "amount", "currency"])
    unmatched = unmatched.sort_values(["side", "date", "id"]).reset_index(drop=True)
    return {"links": pd.DataFrame(links, columns=LINK_COLUMNS), "unmatched": unmatched}
