"""V5.2 -- the one USD->THB rate used to show baht next to dollar figures on the
Dashboard. Chosen on Setup > Initial: a live quote (default) or a fixed rate the
user types. A single rough "today" rate for display only -- the Tax pages use the
BOT rate of each transaction's own date (core/fx_rates.py), never this one.

Pure helpers; the live quote comes from core.market_data.fetch_usd_thb_rate.
"""

from __future__ import annotations

DEFAULT_RATE = 33.0
MODE_KEY = "thb_rate_mode"
FIXED_KEY = "thb_fixed_rate"
MODE_LIVE = "live"
MODE_FIXED = "fixed"


def _fixed_rate(settings: dict) -> float | None:
    try:
        v = float(settings.get(FIXED_KEY))
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None


def resolve_rate(settings: dict, live_rate: float | None) -> tuple[float, str]:
    """(rate, how) -- how is 'fixed', 'live' or 'default' (live quote unavailable).
    A fixed mode with no valid saved rate falls back to live."""
    if settings.get(MODE_KEY) == MODE_FIXED:
        fixed = _fixed_rate(settings)
        if fixed:
            return fixed, MODE_FIXED
    if live_rate and live_rate > 0:
        return float(live_rate), MODE_LIVE
    return DEFAULT_RATE, "default"


def baht(usd: float, rate: float) -> str:
    """'฿41,383' / '−฿8,050' -- whole baht, it's a rough reference."""
    v = usd * rate
    return f"฿{v:,.0f}" if v >= 0 else f"−฿{-v:,.0f}"


def usd_thb(usd: float, rate: float) -> str:
    """'$1,234.56 (฿41,383)' -- a dollar figure with its baht in brackets."""
    dollars = f"${usd:,.2f}" if usd >= 0 else f"−${-usd:,.2f}"
    return f"{dollars} ({baht(usd, rate)})"
