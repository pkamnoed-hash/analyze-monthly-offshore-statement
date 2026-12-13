"""V5.0 B9 -- USD->THB daily rates for converting remitted money into baht.

Interim source: Frankfurter's Bank of Thailand dataset (keyless, daily since 2002,
labelled "commercial bank" -- the exact BOT series is not documented there). The
official BOT gateway (gateway.api.bot.or.th, needs a free registered key) can be
added later as another `source`; both can coexist in the fx_rates table.

Pure helpers here, plus `download_frankfurter` (the one HTTP call), shared by
scripts/fetch_fx_rates.py and the "Update BOT rates" button on Setup > Initial.
"""

from __future__ import annotations

import pandas as pd

SOURCE_FRANKFURTER_BOT = "frankfurter-bot"
FRANKFURTER_URL = "https://api.frankfurter.dev/v2/rates?base=USD&quotes=THB&providers=bot&from={start}&to={end}"
MAX_LOOKBACK_DAYS = 7  # weekends + Thai holiday runs; anything longer is a data gap


def rows_from_frankfurter(payload: list) -> list[dict]:
    """[{"date","base","quote","rate"}, ...] -> fx_rates rows."""
    return [{"rate_date": p["date"], "base": p["base"].upper(), "quote": p["quote"].upper(),
             "rate": float(p["rate"]), "source": SOURCE_FRANKFURTER_BOT, "rate_type": "commercial bank"}
            for p in payload if p.get("rate") is not None]


def download_frankfurter(start: str, end: str, timeout: int = 60) -> list[dict]:
    """Fetch USD->THB daily rates for [start, end] (ISO dates) as fx_rates rows."""
    import json
    import urllib.request

    req = urllib.request.Request(FRANKFURTER_URL.format(start=start, end=end),
                                 headers={"User-Agent": "portfolio-tax-tool/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return rows_from_frankfurter(json.load(resp))


def rate_on(rates: pd.DataFrame, when) -> tuple[float | None, pd.Timestamp | None]:
    """Rate published on `when`, else the latest within MAX_LOOKBACK_DAYS before it
    (no publication on weekends/holidays). Returns (rate, date used) or (None, None)."""
    if rates.empty:
        return None, None
    when = pd.Timestamp(when).normalize()
    prior = rates[(rates["rate_date"] <= when) & (rates["rate_date"] >= when - pd.Timedelta(days=MAX_LOOKBACK_DAYS))]
    if prior.empty:
        return None, None
    row = prior.sort_values("rate_date").iloc[-1]
    return float(row["rate"]), pd.Timestamp(row["rate_date"])


def to_thb(amount_usd: float, rates: pd.DataFrame, when) -> float | None:
    rate, _ = rate_on(rates, when)
    return None if rate is None else round(amount_usd * rate, 2)
