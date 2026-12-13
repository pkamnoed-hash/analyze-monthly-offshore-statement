"""V5.0 B8 -- card spending (Dime! Nern card), classified under remittance rule ข.

The card's real export/notification fields are not known yet, so the table keeps a few
core fields plus the original text (raw_text) and any extra fields as JSON (extra_json).
Classification depends only on what the money was paid FROM and WHERE it was spent:

1. paid in THB from a Thai account (Save / Nern)      -> no_tax_event
   (the money was already in Thailand; it became taxable, if at all, when it left Alpaca)
2. paid from the USD wallet while in Thailand          -> review   ("รอตรวจสอบ")
3. paid from the USD wallet outside Thailand           -> not_remittance
anything else / missing info                           -> review
"""

from __future__ import annotations

import json

THAI_ACCOUNTS = {"save", "nern"}
USD_ACCOUNTS = {"dime_usd", "fcd"}
CASES = ("no_tax_event", "review", "not_remittance")

CARD_COLUMNS = ["txn_date", "amount", "currency", "funding_account", "merchant", "country",
                "tax_case", "external_id", "raw_text", "extra_json", "evidence_path", "source"]


def classify_card_txn(currency: str | None, funding_account: str | None, country: str | None) -> str:
    cur = (currency or "").upper()
    acct = (funding_account or "").lower()
    ctry = (country or "").upper()
    if acct in THAI_ACCOUNTS and cur == "THB":
        return "no_tax_event"
    if acct in USD_ACCOUNTS:
        if ctry and ctry != "TH":
            return "not_remittance"
        return "review"
    return "review"


def card_row(*, txn_date, amount, currency, funding_account, merchant=None, country=None,
             raw_text=None, extra: dict | None = None, evidence_path=None, source="manual",
             external_id=None) -> dict:
    """Normalise one transaction into a card_transactions row. external_id defaults to
    date|amount|currency|merchant so re-importing the same export adds nothing."""
    amount = round(abs(float(amount)), 2)
    currency = (currency or "").upper()
    ext = external_id or f"{txn_date}|{amount:.2f}|{currency}|{(merchant or '').strip().lower()}"
    return {
        "txn_date": str(txn_date)[:10], "amount": amount, "currency": currency,
        "funding_account": (funding_account or "").lower() or None, "merchant": merchant,
        "country": (country or "").upper() or None,
        "tax_case": classify_card_txn(currency, funding_account, country),
        "external_id": ext, "raw_text": raw_text,
        "extra_json": json.dumps(extra, ensure_ascii=False, sort_keys=True) if extra else None,
        "evidence_path": evidence_path, "source": source,
    }
