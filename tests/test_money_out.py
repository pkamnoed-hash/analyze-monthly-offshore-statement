"""V5.0 B7 -- money out + allocations: over-cut, double-cut, delete returns the amount,
filed-year lock, proposal order."""

import sqlite3

import pandas as pd
import pytest

from core import db
from core import money_out as mo

LOTS = pd.DataFrame([
    # lot_id, kind, date, before2024, taxable, allocatable, amount, evidence
    ("P-1", "principal", "2023-06-01", True, False, True, 1000.0, "bank_linked:save_out#1"),
    ("P-2", "principal", "2024-02-01", False, False, True, 500.0, "unproven"),
    ("D-1", "dividend", "2023-09-01", True, False, True, 40.0, None),
    ("G-1", "gain", "2024-03-01", False, True, True, 300.0, None),
    ("D-2", "dividend", "2024-04-01", False, True, True, 60.0, None),
    ("G-2", "loss", "2024-05-01", False, False, False, -80.0, None),
    ("G-9", "gain", "2025-01-01", False, True, True, 999.0, None),  # arises after the money-outs below
], columns=["lot_id", "kind", "date", "arose_before_2024", "taxable_on_remit", "allocatable", "amount_usd", "evidence"])
LOTS["date"] = pd.to_datetime(LOTS["date"])
NO_ALLOC = pd.DataFrame(columns=["money_out_id", "lot_id", "amount_usd"])


def test_principal_rule_uses_proven_principal_then_pre2024_income_then_oldest():
    s = mo.suggest_allocation(LOTS, NO_ALLOC, 1100.0, "2024-06-30", "principal")
    assert s["allocations"] == [{"lot_id": "P-1", "amount_usd": 1000.0}, {"lot_id": "D-1", "amount_usd": 40.0},
                                {"lot_id": "G-1", "amount_usd": 60.0}]
    assert s["taxable_usd"] == 60.0 and s["shortfall"] == 0.0


def test_profit_rule_takes_income_oldest_first():
    s = mo.suggest_allocation(LOTS, NO_ALLOC, 350.0, "2024-06-30", "profit")
    assert [a["lot_id"] for a in s["allocations"]] == ["D-1", "G-1", "D-2"]
    assert s["taxable_usd"] == 310.0


def test_unproven_principal_and_future_lots_never_proposed_and_shortfall_reported():
    s = mo.suggest_allocation(LOTS, NO_ALLOC, 2000.0, "2024-06-30", "principal")
    ids = [a["lot_id"] for a in s["allocations"]]
    assert "P-2" not in ids and "G-9" not in ids
    assert s["shortfall"] == 2000.0 - 1400.0


def test_over_cut_is_rejected():
    errs = mo.validate_allocation(LOTS, NO_ALLOC, [{"lot_id": "G-1", "amount_usd": 301.0}], 301.0, "2024-06-30")
    assert any("only $300.00 left" in e for e in errs)


def test_double_cut_is_rejected_and_edit_ignores_its_own_old_cut():
    existing = pd.DataFrame([{"money_out_id": 1, "lot_id": "G-1", "amount_usd": 250.0}])
    errs = mo.validate_allocation(LOTS, existing, [{"lot_id": "G-1", "amount_usd": 100.0}], 100.0, "2024-06-30")
    assert any("only $50.00 left" in e for e in errs)
    assert mo.validate_allocation(LOTS, existing, [{"lot_id": "G-1", "amount_usd": 300.0}], 300.0, "2024-06-30",
                                  money_out_id=1) == []
    # same lot twice inside one request is also a double cut
    errs = mo.validate_allocation(LOTS, NO_ALLOC, [{"lot_id": "D-2", "amount_usd": 40.0}] * 2, 80.0, "2024-06-30")
    assert any("only $60.00 left" in e for e in errs)


def test_loss_future_lot_and_total_mismatch_rejected():
    errs = mo.validate_allocation(LOTS, NO_ALLOC, [{"lot_id": "G-2", "amount_usd": 10.0},
                                                   {"lot_id": "G-9", "amount_usd": 10.0}], 25.0, "2024-06-30")
    assert any("loss lot cannot be used" in e for e in errs)
    assert any("after the money left" in e for e in errs)
    assert any("money out is $25.00" in e for e in errs)


def test_summary_converts_taxable_part_to_thb():
    picks = [{"lot_id": "P-1", "amount_usd": 100.0}, {"lot_id": "G-1", "amount_usd": 50.0}]
    s = mo.allocation_summary(LOTS, picks, 35.0)
    assert s == {"by_kind": {"principal": 100.0, "gain": 50.0}, "taxable_usd": 50.0, "taxable_thb": 1750.0}


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    db.init_db(conn=c)
    return c


def _rec(date="2024-06-30", amount=300.0):
    return {"out_date": date, "kind": "remit", "amount_usd": amount, "fx_rate": 36.5, "destination": "fcd",
            "rule": "principal"}


def test_delete_returns_amount_to_lot(conn):
    mid = db.save_money_out(_rec(), [{"lot_id": "G-1", "amount_usd": 300.0}], conn=conn)
    alloc = db.fetch_money_out_allocations(conn=conn)
    assert mo.remaining(LOTS, alloc)["G-1"] == 0.0
    db.delete_money_out(mid, conn=conn)
    alloc = db.fetch_money_out_allocations(conn=conn)
    assert alloc.empty and mo.remaining(LOTS, alloc)["G-1"] == 300.0
    assert db.fetch_money_out(conn=conn).empty


def test_edit_replaces_allocations(conn):
    mid = db.save_money_out(_rec(), [{"lot_id": "G-1", "amount_usd": 300.0}], conn=conn)
    db.save_money_out(_rec(amount=100.0), [{"lot_id": "P-1", "amount_usd": 100.0}], money_out_id=mid, conn=conn)
    alloc = db.fetch_money_out_allocations(conn=conn)
    assert list(alloc["lot_id"]) == ["P-1"] and db.fetch_money_out(conn=conn).iloc[0]["amount_usd"] == 100.0


def test_filed_year_is_locked(conn):
    mid = db.save_money_out(_rec(), [{"lot_id": "G-1", "amount_usd": 300.0}], conn=conn)
    with pytest.raises(db.LockedYearError):
        db.delete_money_out(mid, filed_years={2024}, conn=conn)
    with pytest.raises(db.LockedYearError):
        db.save_money_out(_rec(date="2025-01-05"), [], money_out_id=mid, filed_years={2024}, conn=conn)
    with pytest.raises(db.LockedYearError):
        db.save_money_out(_rec(), [], filed_years={2024}, conn=conn)
    assert len(db.fetch_money_out_allocations(conn=conn)) == 1  # nothing changed
