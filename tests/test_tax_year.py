"""V5.1 -- Tax Year workspace: year items, gross-up + DTA credit, WHT refund offset,
estimate, simulation, checklist, requests, alerts, export, and the new DB tables."""

import io
import sqlite3

import pandas as pd
import pytest

from core import db
from core import tax_year as ty

COLS = ["lot_id", "kind", "date", "arose_before_2024", "taxable_on_remit", "allocatable", "amount_usd",
        "gross_usd", "wht_usd", "symbol", "port", "origin", "evidence"]
LOTS = pd.DataFrame([
    ("P-1", "principal", "2024-01-10", False, False, True, 1000.0, None, None, None, None, "STKSWI1", "bank_linked:fcd_out#1"),
    ("P-2", "principal", "2024-02-10", False, False, True, 500.0, None, None, None, None, "STKSWI2", "unproven"),
    ("D-0", "dividend", "2023-09-01", True, False, True, 40.0, 47.06, 7.06, "VTI", "Dividend", None, None),
    ("G-1", "gain", "2024-03-01", False, True, True, 300.0, None, None, "AAPL", "Growth", "sell #11 <- buy #3", None),
    ("D-1", "dividend", "2024-04-01", False, True, True, 85.0, 100.0, 15.0, "SCHD", "Dividend", None, None),
    ("D-2", "dividend", "2024-05-01", False, True, True, 10.0, None, None, "O", "Dividend", None, None),
    ("R-1", "wht_refund", "2025-03-01", False, False, True, 5.0, None, None, None, None, "refund", None),
], columns=COLS)
LOTS["date"] = pd.to_datetime(LOTS["date"])
MONEY_OUT = pd.DataFrame([
    {"id": 1, "out_date": pd.Timestamp("2024-07-01"), "kind": "remit", "amount_usd": 1225.0, "fx_rate": 36.0,
     "evidence_path": "1-Remittance/2024/slip_20240701.pdf"},
    {"id": 2, "out_date": pd.Timestamp("2025-01-15"), "kind": "remit", "amount_usd": 10.0, "fx_rate": None,
     "evidence_path": None},
])
ALLOC = pd.DataFrame([
    {"id": 1, "money_out_id": 1, "lot_id": "P-1", "amount_usd": 800.0},
    {"id": 2, "money_out_id": 1, "lot_id": "D-0", "amount_usd": 40.0},
    {"id": 3, "money_out_id": 1, "lot_id": "G-1", "amount_usd": 300.0},
    {"id": 4, "money_out_id": 1, "lot_id": "D-1", "amount_usd": 85.0},
    {"id": 5, "money_out_id": 2, "lot_id": "D-2", "amount_usd": 10.0},
])
FX = pd.DataFrame({"rate_date": pd.to_datetime(["2025-01-14"]), "rate": [34.0]})
NO_EXCL = pd.DataFrame(columns=["allocation_id", "tax_year"])


def items_2024(exclusions=NO_EXCL):
    return ty.year_items(ty.all_items(LOTS, ALLOC, MONEY_OUT, FX, exclusions), 2024)


def test_year_items_split_taxable_from_principal_and_pre2024():
    it = items_2024().set_index("lot_id")
    assert list(it.index) == ["D-0", "P-1", "G-1", "D-1"]  # by lot date within a money-out
    assert not it.loc["P-1", "taxable"] and it.loc["P-1", "reason"].startswith("เงินต้น")
    assert not it.loc["D-0", "taxable"] and "ก่อน 2567" in it.loc["D-0", "reason"]
    assert it.loc["G-1", "line"] == "40(4)(ช)" and it.loc["G-1", "income_thb"] == 300 * 36.0
    # dividends are declared gross; WHT is the credit
    assert it.loc["D-1", "gross_usd"] == 100.0 and it.loc["D-1", "wht_usd"] == 15.0
    assert it.loc["D-1", "income_thb"] == 3600.0 and it.loc["D-1", "wht_thb"] == 540.0


def test_partial_dividend_cut_grosses_up_pro_rata():
    alloc = ALLOC.copy()
    alloc.loc[alloc["lot_id"] == "D-1", "amount_usd"] = 42.5
    it = ty.year_items(ty.all_items(LOTS, alloc, MONEY_OUT, FX, NO_EXCL), 2024).set_index("lot_id")
    assert it.loc["D-1", "gross_usd"] == 50.0 and it.loc["D-1", "wht_usd"] == 7.5


def test_missing_rate_falls_back_to_bot_table_and_missing_gross_is_flagged():
    it = ty.year_items(ty.all_items(LOTS, ALLOC, MONEY_OUT, FX, NO_EXCL), 2025).iloc[0]
    assert it["fx_rate"] == 34.0
    assert it["gross_missing"] and it["gross_usd"] == 10.0 and it["income_thb"] == 340.0


def test_summary_lines_credit_and_exclusion():
    s = ty.year_summary(items_2024())
    assert [l["line"] for l in s["lines"]] == ["40(4)(ช)", "40(4)(ข)"]
    assert s["total_income_thb"] == 10800.0 + 3600.0
    assert s["credit_thb"] == 540.0 and s["principal_usd"] == 800.0 and s["not_taxable_usd"] == 840.0
    excl = pd.DataFrame([{"allocation_id": 3, "tax_year": 2024}])
    s2 = ty.year_summary(items_2024(excl))
    assert s2["total_income_thb"] == 3600.0 and s2["excluded_usd"] == 300.0


def test_wht_refund_is_not_income_and_lowers_the_credit_pro_rata():
    # $5 refunded in 2025 belongs to 2024 dividends (WHT $15) -> one third of each one's WHT
    assert ty.refund_share(LOTS) == {2024: pytest.approx(5 / 15)}
    items = ty.all_items(LOTS, ALLOC, MONEY_OUT, FX, NO_EXCL)
    off = ty.refund_offsets(LOTS, items)
    assert off == {2024: {"usd": 5.0, "thb": 180.0}}
    half = ALLOC.copy()
    half.loc[half["lot_id"] == "D-1", "amount_usd"] = 42.5  # only half the dividend remitted
    off_half = ty.refund_offsets(LOTS, ty.all_items(LOTS, half, MONEY_OUT, FX, NO_EXCL))
    assert off_half[2024]["usd"] == 2.5
    s = ty.year_summary(ty.year_items(items, 2024), off.get(2024))
    assert s["credit_thb"] == 540.0 - 180.0


def test_estimate_caps_credit_at_thai_tax_on_dividends():
    s = ty.year_summary(items_2024())
    e10 = ty.estimate(s, 0.10)
    assert e10["gross_tax"] == 1440.0 and e10["credit"] == 360.0 and e10["credit_capped"]
    e20 = ty.estimate(s, 0.20)
    assert e20["credit"] == 540.0 and not e20["credit_capped"] and e20["net"] == 2880.0 - 540.0


def test_simulation_principal_first_is_cheaper_than_profit_first():
    no_alloc = pd.DataFrame(columns=["id", "money_out_id", "lot_id", "amount_usd"])
    res = {r["rule"]: r for r in ty.simulate(LOTS, no_alloc, 400.0, "2024-12-31", 35.0, 0.20)}
    assert res["principal"]["taxable_thb"] == 0.0 and res["principal"]["estimate"]["net"] == 0.0
    assert res["profit"]["taxable_thb"] > 0
    assert ty.proven_principal_left(LOTS, ALLOC) == 200.0


def test_year_status_and_dates():
    assert ty.year_status(items_2024()) == "preparing"
    assert ty.year_status(ty.year_items(ty.all_items(LOTS, ALLOC, MONEY_OUT, FX, NO_EXCL), 2026)) == "not_yet"
    assert ty.year_status(items_2024(), "2025-03-25") == "filed"
    assert ty.statute_end("2025-03-25") == pd.Timestamp("2030-03-25")
    assert ty.filing_deadline(2024) == pd.Timestamp("2025-03-31") and ty.thai_year(2025) == 2568


def test_checklist_items_and_overrides():
    links = pd.DataFrame([{"to_side": "alpaca_deposit", "to_id": 1, "from_side": "fcd_out", "from_id": 7,
                           "to_amount": 1000.0, "to_date": pd.Timestamp("2024-01-10")}])
    bank = pd.DataFrame([{"id": 7, "trade_date": pd.Timestamp("2024-01-10"), "amount": 1000.0,
                          "evidence_path": "5-Principal/FCD-3493/KKP_STATEMENT_20240201.pdf"}])
    cash = pd.DataFrame([{"id": 1, "trade_date": pd.Timestamp("2024-01-10"), "amount_usd": 1000.0, "evidence_path": None}])
    ck = ty.checklist(2024, items_2024(), LOTS, MONEY_OUT, links, bank, cash)
    keys = dict(zip(ck["item_key"], ck["status"]))
    assert keys["slip:1"] == "have" and keys["bot_rates"] == "have"
    assert keys["bank:5-Principal/FCD-3493/KKP_STATEMENT_20240201.pdf"] == "have"
    assert keys["confirm:G-1"] == "missing" and keys["1042s:2024"] == "missing"
    assert {"alpaca_monthly:2024-01", "alpaca_monthly:2024-03", "alpaca_monthly:2024-04"} <= set(keys)
    assert "1042s:2023" not in keys  # pre-2024 dividend is not filed
    ov = pd.DataFrame([{"tax_year": 2024, "item_key": "1042s:2024", "status": "have",
                        "evidence_path": "6-Dividend/1042-S_2024.pdf", "note": None}])
    ck2 = ty.checklist(2024, items_2024(), LOTS, MONEY_OUT, links, bank, cash, ov).set_index("item_key")
    assert ck2.loc["1042s:2024", "status"] == "have" and ck2.loc["1042s:2024", "evidence_path"].endswith("2024.pdf")
    p = ty.checklist_progress(ck2.reset_index())
    assert p["required"] == len(ck2) and p["missing"] == p["required"] - p["have"]


def test_suggested_requests_group_months_into_ranges():
    un = pd.DataFrame([
        {"side": "save_out", "id": 1, "date": "2024-10-03"}, {"side": "save_out", "id": 2, "date": "2024-11-03"},
        {"side": "save_out", "id": 3, "date": "2025-02-03"}, {"side": "fcd_in", "id": 4, "date": "2025-06-20"},
    ])
    res = pd.DataFrame([{"item_side": "fcd_in", "item_id": 4}])
    s = ty.suggested_requests(un, res)
    assert len(s) == 1 and s.iloc[0]["period"] == "2024-10 – 2024-11, 2025-02" and s.iloc[0]["items"] == 3


def test_alerts_cover_missing_docs_reviews_deadline_and_statute():
    s = ty.year_summary(items_2024())
    ck = pd.DataFrame({"status": ["have", "missing"]})
    req = pd.DataFrame({"status": ["requested", "received"]})
    texts = [a["text"] for a in ty.alerts(2024, s, ck, 3, req, "preparing", today="2025-02-01")]
    assert any("ขาด 1" in t for t in texts) and any("รอตรวจสอบ 3" in t for t in texts)
    assert any("ยังไม่ได้รับ 1" in t for t in texts) and any("กำหนดยื่น" in t for t in texts)
    filed = [a["text"] for a in ty.alerts(2024, s, ck, 0, None, "filed", "2025-03-25", today="2025-04-01")]
    assert any("2030-03-25" in t for t in filed)


def test_export_workbook_has_the_sheets():
    from openpyxl import load_workbook

    it = items_2024()
    s = ty.year_summary(it)
    data = ty.export_workbook(2024, it, s, ty.estimate(s, 0.2), ty.checklist(2024, it, LOTS, MONEY_OUT),
                              pd.DataFrame([{"document": "Form 1042-S", "period": "2024", "use_for": "DTA",
                                             "request_from": "Dime", "channel": "LINE", "requested_on": "2026-12-07",
                                             "status": "requested"}]))
    wb = load_workbook(io.BytesIO(data))
    assert wb.sheetnames == ["สรุป", "ภ.ง.ด.90", "รายการ", "รายการเอกสาร", "คำขอเอกสาร"]
    assert wb["ภ.ง.ด.90"].max_row == 1 + 2 + 2  # header + 2 income lines + credit + estimate


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    db.init_db(conn=c)
    yield c
    c.close()


def test_db_tax_year_tables_round_trip(conn):
    db.set_tax_year_rate(2024, 0.2, conn=conn)
    db.set_tax_year_filed(2024, "2025-03-25", conn=conn)
    assert db.filed_years(conn=conn) == {2024}
    db.set_tax_year_filed(2024, None, conn=conn)
    assert db.filed_years(conn=conn) == set() and db.fetch_tax_years(conn=conn).iloc[0]["top_rate"] == 0.2

    db.set_tax_year_exclusion(3, 2024, True, conn=conn)
    assert list(db.fetch_tax_year_exclusions(conn=conn)["allocation_id"]) == [3]
    db.set_tax_year_exclusion(3, 2024, False, conn=conn)
    assert db.fetch_tax_year_exclusions(conn=conn).empty

    db.set_tax_checklist_item(2024, "1042s:2024", "have", "6-Dividend/x.pdf", conn=conn)
    db.set_tax_checklist_item(2024, "1042s:2024", "missing", None, conn=conn)
    ck = db.fetch_tax_checklist(conn=conn)
    assert len(ck) == 1 and ck.iloc[0]["status"] == "missing"
    with pytest.raises(Exception):
        db.set_tax_checklist_item(2024, "x", "bogus", conn=conn)

    rid = db.save_doc_request({"document": "Form 1042-S", "period": "2023-2025", "request_from": "Dime"}, conn=conn)
    assert db.fetch_doc_requests(conn=conn).iloc[0]["status"] == "not_requested"
    db.save_doc_request({"document": "Form 1042-S", "status": "received"}, request_id=rid, conn=conn)
    assert db.fetch_doc_requests(conn=conn).iloc[0]["status"] == "received"
    db.delete_doc_request(rid, conn=conn)
    assert db.fetch_doc_requests(conn=conn).empty


def test_replace_exclusions_is_one_complete_set_per_year(conn):
    db.set_tax_year_exclusion(999, 2023, True, conn=conn)  # another year: untouched
    db.replace_tax_year_exclusions(2024, list(range(1, 251)), conn=conn)
    ex = db.fetch_tax_year_exclusions(conn=conn)
    assert len(ex[ex["tax_year"] == 2024]) == 250
    db.replace_tax_year_exclusions(2024, [5, 5, 7], conn=conn)
    ex = db.fetch_tax_year_exclusions(conn=conn)
    assert sorted(ex.loc[ex["tax_year"] == 2024, "allocation_id"]) == [5, 7]
    db.replace_tax_year_exclusions(2024, [], conn=conn)
    assert list(db.fetch_tax_year_exclusions(conn=conn)["allocation_id"]) == [999]
