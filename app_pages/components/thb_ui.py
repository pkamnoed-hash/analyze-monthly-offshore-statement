"""V5.2 -- baht next to dollar figures, shared by every page that shows portfolio money
(Dashboard, Stock/Option Monitor, Rebalance, Target Allocation, Record Trade/Dividend).

One rate for the whole app, chosen on Setup > Initial (cached_db.thb_rate()). Display
only -- the Tax pages keep using the BOT rate of each transaction's own date.
"""

import html as _html

import pandas as pd
import streamlit as st

import cached_db
from app_pages.components.i18n_ui import t
from core.thb import baht, usd_thb

# Header already says (฿), so the cell is a plain number.
THB_COL = st.column_config.NumberColumn(format="localized")


def rate() -> float:
    return cached_db.thb_rate()[0]


def rate_note() -> str:
    """'฿ in brackets at 34.07 THB/USD (today's live quote) · change it in Setup → Initial'"""
    r, how, _ = cached_db.thb_rate()
    kind = {"live": t("today's live quote"), "fixed": t("your fixed rate")}.get(how, t("default rate"))
    return t("฿ in brackets at {rate} THB/USD ({kind}) · change it in Setup → Initial", rate=f"{r:,.2f}", kind=kind)


def money(usd) -> str:
    """'$1,234.56 (฿41,383)'. Contains '$' -- escape it (see md()) before st.markdown/caption."""
    return usd_thb(usd, rate())


def md(text: str) -> str:
    """Escape '$' so two amounts in one markdown string never pair up as inline math."""
    return text.replace("$", "\\$")


def with_thb(df, cols):
    """Insert a '<col> (฿)' twin right after each dollar column that exists -- a table cell
    can't hold '$x (฿y)' and still sort by number."""
    df = df.copy()
    r = rate()
    for col in cols:
        if col in df.columns:
            df.insert(df.columns.get_loc(col) + 1, f"{col} (฿)",
                      (pd.to_numeric(df[col], errors="coerce") * r).round(0))
    return df


def thb_column_config(cols) -> dict:
    return {f"{c} (฿)": THB_COL for c in cols}


def money_metric(col, label, usd, help=None, note=None):
    """Like st.metric, but '$x' with '(฿y)' beside it that wraps instead of being cut to
    '...' (st.metric never wraps). `help` shows on hovering the ⓘ."""
    # &#36; instead of "$": two bare $ in one markdown block pair up as inline math
    tip = ""
    if help:
        tip_text = _html.escape(help, quote=True).replace("$", "&#36;")
        tip = f" <span title='{tip_text}' style='cursor:help;opacity:.7'>ⓘ</span>"
    dollars = f"${usd:,.2f}" if usd >= 0 else f"−${-usd:,.2f}"
    extra = (f"<div style='font-size:0.8rem;opacity:.75;margin-top:2px'>{_html.escape(note).replace('$', '&#36;')}</div>"
             if note else "")
    col.markdown(
        f"<div style='font-size:0.875rem;margin-bottom:2px'>{_html.escape(label)}{tip}</div>"
        f"<div style='font-size:2.1rem;line-height:1.2'>{dollars.replace('$', '&#36;')} "
        f"<span style='font-size:1.1rem;opacity:.75;white-space:nowrap'>({baht(usd, rate())})</span></div>"
        + extra,
        unsafe_allow_html=True,
    )
