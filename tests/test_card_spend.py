"""V5.0 B8 -- Nern card spending: the three rule-ข cases + loose storage."""

import json
import sqlite3

import pytest

from core import card_spend as cs
from core import db


@pytest.mark.parametrize("currency,account,country,expected", [
    ("THB", "save", "TH", "no_tax_event"),     # 1. THB from a Thai account
    ("THB", "nern", None, "no_tax_event"),
    ("USD", "dime_usd", "TH", "review"),       # 2. USD wallet, spent in Thailand
    ("USD", "dime_usd", None, "review"),       #    country unknown -> still review, never guessed
    ("USD", "dime_usd", "JP", "not_remittance"),  # 3. USD wallet, spent abroad
    ("THB", None, "TH", "review"),             # unknown funding account
])
def test_three_cases(currency, account, country, expected):
    assert cs.classify_card_txn(currency, account, country) == expected


def test_row_keeps_unknown_fields_and_reimport_is_noop():
    row = cs.card_row(txn_date="2026-11-02", amount=-120.5, currency="thb", funding_account="Save",
                      merchant="Cafe", country="th", raw_text="line from export", extra={"mcc": "5814"})
    assert row["amount"] == 120.5 and row["currency"] == "THB" and row["tax_case"] == "no_tax_event"
    assert json.loads(row["extra_json"]) == {"mcc": "5814"}
    conn = sqlite3.connect(":memory:")
    db.init_db(conn=conn)
    assert db.insert_card_transactions([row], conn=conn) == 1
    assert db.insert_card_transactions([row], conn=conn) == 0
    df = db.fetch_card_transactions(conn=conn)
    assert df.iloc[0]["raw_text"] == "line from export" and df.iloc[0]["money_out_id"] is None
