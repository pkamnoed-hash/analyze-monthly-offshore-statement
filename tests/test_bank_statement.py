"""V5.0 B4 -- KKP bank statement parsing (synthetic text, no PDFs / PII)."""

import sqlite3

import pytest

from core import bank_statement as bs
from core import db

NB = "\xa0"

DEP002 = "\n".join([
    "STATEMENT OF DEPOSIT ACCOUNT",
    f"ACCOUNT{NB}NO. 1234567890 BRANCH X",
    f"BALANCE{NB}AVAILABLE 328.10 BALANCE{NB}AVAILABLE{NB}NET 328.10",
    "03/01/2023 B/F 0.00 1",
    "03/01/2023 PPI 1,000.00 1,000.00 1 PROMPTPAY",
    "03/01/2023 XWN 499.83 500.17 1 KKAPI",
    "03/01/2023 PPI 500.00 1,000.17 1 PROMPTPAY",
    "03/01/2023 XWN 499.92 500.25 1 KKAPI",
    "03/01/2023 XWN 172.15 328.10 1 KKAPI",
])

KKP = "\n".join([
    f"Statement{NB}of{NB}Deposit{NB}Account",
    f"Period 01/12/2025{NB}-{NB}07/12/2026",
    f"Account{NB}No. ######3094",
    f"Currency THB",
    f"Outstanding{NB}Balance 68,894.59",
    f"01/12/2025 Balance{NB}Forward 20,000.00",
    "02/12/2025 Transfer-out 1,000.00 19,000.00 KKAPI",
    f"21/12/2025 Transfer-in{NB}Other",
    "Bank",
    "50,000.00 69,000.00 PROMPTPAY",
    "22/12/2025 Interest 0.41 69,000.41 DD4400",
    "23/12/2025 Transfer-out 105.82 68,894.59 DIME",
])


def test_dep002_parses_and_balances():
    p = bs.parse_statement_text(DEP002)
    assert p["format"] == "dep002" and p["currency"] == "THB" and p["account_last4"] == "7890"
    assert [r["direction"] for r in p["rows"]] == ["in", "out", "in", "out", "out"]
    assert p["rows"][1] == {"trade_date": "2023-01-03", "direction": "out", "amount": 499.83,
                            "balance": 500.17, "code": "XWN", "description": None, "channel": "KKAPI"}
    assert p["check_ok"] and p["check_diff"] == 0


def test_dep002_ambiguous_code_uses_balance():
    text = "03/01/2023 B/F 100.00 1\n04/01/2023 ADJ 10.00 90.00 1 X\nBALANCE AVAILABLE 90.00"
    p = bs.parse_dep002_text(text)
    assert p["rows"][0]["direction"] == "out" and p["check_ok"]


def test_kkp_wrapped_line_and_header():
    p = bs.parse_statement_text(KKP)
    assert p["format"] == "kkp" and p["account_last4"] == "3094" and p["currency"] == "THB"
    assert (p["period_start"], p["period_end"]) == ("2025-12-01", "2026-12-07")
    other = p["rows"][1]
    assert other["description"] == "Transfer-in Other Bank" and other["direction"] == "in"
    assert other["amount"] == 50000.0 and other["channel"] == "PROMPTPAY"
    assert [r["direction"] for r in p["rows"]] == ["out", "in", "in", "out"]
    assert p["check_ok"]


def test_balance_mismatch_fails_check():
    p = bs.parse_statement_text(KKP.replace("Outstanding\xa0Balance 68,894.59", "Outstanding Balance 1.00"))
    assert not p["check_ok"] and p["check_diff"] != 0


def test_unknown_description_is_reported_not_guessed():
    p = bs.parse_statement_text(KKP.replace("Interest 0.41", "Mystery 0.41"))
    assert len(p["unparsed"]) == 1 and not p["check_ok"]


def test_unknown_layout_raises():
    with pytest.raises(ValueError):
        bs.parse_statement_text("hello")


def test_overlapping_statements_store_once():
    conn = sqlite3.connect(":memory:")
    db.init_db(conn=conn)
    p = bs.parse_statement_text(KKP)
    a = bs.to_bank_movement_rows(p, "save", "5-Principal/Save-3094/a.pdf")
    b = bs.to_bank_movement_rows(p, "save", "5-Principal/Save-3094/b.pdf")
    assert db.insert_bank_movements(a, conn=conn) == 4
    assert db.insert_bank_movements(b, conn=conn) == 0
    df = db.fetch_bank_movements(conn=conn)
    assert len(df) == 4 and set(df["evidence_path"]) == {"5-Principal/Save-3094/a.pdf"}
    assert df["account_last4"].str.len().eq(4).all()
