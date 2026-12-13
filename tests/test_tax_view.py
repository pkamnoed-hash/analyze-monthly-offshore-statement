"""V5.0 -- read models behind the Tax pages."""

import pandas as pd

from core import tax_view as tv


def _lots():
    df = pd.DataFrame([
        ("P-1", "principal", "2023-06-01", True, False, True, 1000.0, None, None, "bank_linked:save_out#1"),
        ("P-2", "principal", "2024-02-01", False, False, True, 500.0, None, None, "unproven"),
        ("D-1", "dividend", "2023-09-01", True, False, True, 40.0, "Dividend", 6.0, None),
        ("G-1", "gain", "2024-03-01", False, True, True, 300.0, "Growth", None, None),
        ("D-2", "dividend", "2024-04-01", False, True, True, 60.0, "Dividend", 9.0, None),
        ("G-2", "loss", "2024-05-01", False, False, False, -80.0, "Growth", None, None),
    ], columns=["lot_id", "kind", "date", "arose_before_2024", "taxable_on_remit", "allocatable", "amount_usd",
                "port", "wht_usd", "evidence"])
    df["date"] = pd.to_datetime(df["date"])
    df["tax_year"] = df["date"].dt.year
    return df


MONEY_OUT = pd.DataFrame([
    {"id": 1, "out_date": pd.Timestamp("2024-06-30"), "kind": "remit", "amount_usd": 400.0, "fx_rate": 36.0,
     "evidence_path": "1-Remittance/2024/slip_20240630.pdf"},
    {"id": 2, "out_date": pd.Timestamp("2025-01-10"), "kind": "nern_card", "amount_usd": 50.0, "fx_rate": 34.0,
     "evidence_path": None},
])
ALLOC = pd.DataFrame([
    {"money_out_id": 1, "lot_id": "P-1", "amount_usd": 300.0},
    {"money_out_id": 1, "lot_id": "D-2", "amount_usd": 30.0},
    {"money_out_id": 1, "lot_id": "D-1", "amount_usd": 40.0},
    {"money_out_id": 1, "lot_id": "G-1", "amount_usd": 30.0},
    {"money_out_id": 2, "lot_id": "G-1", "amount_usd": 50.0},
])


def test_statuses_and_remaining():
    t = tv.ledger_table(_lots(), ALLOC).set_index("lot_id")
    assert t.loc["P-1", "status"] == "principal" and t.loc["P-2", "status"] == "review"
    assert t.loc["D-1", "status"] == "exempt" and t.loc["G-1", "status"] == "taxable"
    assert t.loc["G-2", "status"] == "loss" and t.loc["G-2", "remaining_usd"] == 0.0
    assert t.loc["G-1", "used_usd"] == 80.0 and t.loc["G-1", "remaining_usd"] == 220.0


def test_dashboard_cards():
    t = tv.ledger_table(_lots(), ALLOC)
    reviews = pd.DataFrame([{"side": "save_out", "id": 9, "resolution": None},
                            {"side": "alpaca_deposit", "id": 2, "resolution": "principal"}])
    m = tv.dashboard_metrics(t, ALLOC, MONEY_OUT, reviews)
    assert m["principal_remaining"] == 700.0 and m["unproven_principal"] == 500.0
    assert m["taxable_remaining"] == 220.0 + 30.0 and m["exempt_remaining"] == 0.0
    assert m["remitted_total"] == 400.0
    assert m["remitted_split"] == {"principal": 300.0, "taxable": 60.0, "exempt": 40.0}
    assert m["nern_total"] == 50.0 and m["losses"] == -80.0
    assert m["wht_total"] == 15.0 and m["wht_used"] == 6.0 + 4.5  # D-1 fully, D-2 half
    assert m["review_count"] == 1


def test_dashboard_year_and_port_filters():
    t = tv.ledger_table(_lots(), ALLOC)
    m = tv.dashboard_metrics(t, ALLOC, MONEY_OUT, None, year=2025)
    assert m["remitted_total"] == 0.0 and m["nern_total"] == 50.0
    g = tv.dashboard_metrics(t, ALLOC, MONEY_OUT, None, port="Growth")
    assert g["taxable_remaining"] == 220.0 and g["remitted_total"] == 30.0


def test_port_table_and_month_grouping():
    t = tv.ledger_table(_lots(), ALLOC)
    p = tv.port_table(t).set_index("port")
    assert p.loc["Dividend", "arisen_usd"] == 100.0 and p.loc["Growth", "remaining_usd"] == 220.0
    assert p.loc["รวม", "arisen_usd"] == 400.0
    g = tv.group_by_month(t)
    assert len(g) == 6 and g.iloc[0]["month"] == "2024-05"


def test_money_out_table_taxable_only_for_remit():
    t = tv.ledger_table(_lots(), ALLOC)
    m = tv.money_out_table(MONEY_OUT, ALLOC, t).set_index("id")
    assert m.loc[1, "taxable_usd"] == 60.0 and m.loc[1, "taxable_thb"] == 2160.0
    assert m.loc[2, "taxable_usd"] == 0.0  # card spend abroad: not brought in
    assert "P-1 $300.00" in m.loc[1, "detail"]
    tr = tv.lot_trace("G-1", ALLOC, MONEY_OUT)
    assert list(tr["money_out_id"]) == [1, 2]


def test_principal_route_direct_and_via_fcd():
    bank = pd.DataFrame([
        {"id": 1, "trade_date": pd.Timestamp("2024-04-01"), "amount": 69999.67},
        {"id": 2, "trade_date": pd.Timestamp("2026-02-03"), "amount": 631.51},
    ])
    cash = pd.DataFrame([
        {"id": 10, "trade_date": pd.Timestamp("2024-04-01"), "amount_usd": 1909.95},
        {"id": 11, "trade_date": pd.Timestamp("2026-02-03"), "amount_usd": 631.51},
    ])
    links = pd.DataFrame([
        {"from_side": "save_out", "from_id": 1, "to_side": "alpaca_deposit", "to_id": 10, "fx_rate": 36.65,
         "from_date": pd.Timestamp("2024-04-01"), "from_amount": 69999.67, "to_date": pd.Timestamp("2024-04-01"),
         "to_amount": 1909.95},
        {"from_side": "fcd_out", "from_id": 2, "to_side": "alpaca_deposit", "to_id": 11, "fx_rate": None,
         "from_date": pd.Timestamp("2026-02-03"), "from_amount": 631.51, "to_date": pd.Timestamp("2026-02-03"),
         "to_amount": 631.51},
        {"from_side": "save_out", "from_id": 3, "to_side": "fcd_in", "to_id": 4, "fx_rate": 31.67,
         "from_date": pd.Timestamp("2026-02-02"), "from_amount": 19999.92, "to_date": pd.Timestamp("2026-02-02"),
         "to_amount": 631.51},
    ])
    a = tv.principal_route(10, links, bank, cash)
    assert [s["step"] for s in a] == ["Save", "Alpaca (STKSWI)"]
    b = tv.principal_route(11, links, bank, cash)
    assert [s["step"] for s in b] == ["Save", "FCD", "Alpaca (STKSWI)"]
    assert tv.principal_route(99, links, bank, cash) == []


def test_evidence_path_suggestion():
    assert tv.evidence_path_for("remit", "2025-10-15") == "1-Remittance/2025/slip_20251015.pdf"
    assert tv.evidence_path_for("nern_card", "2025-10-15") == "Nern-9574/2025/nern_20251015.png"


def test_dropbox_url():
    assert tv.dropbox_url("1-Remittance/2025/slip_20251015.pdf") == \
        "https://www.dropbox.com/home/Dime%20%28Tax%29/1-Remittance/2025?preview=slip_20251015.pdf"
    assert tv.dropbox_url("5-Principal/Save-3094") == "https://www.dropbox.com/home/Dime%20%28Tax%29/5-Principal/Save-3094"
    assert tv.dropbox_url("  ") is None and tv.dropbox_url(None) is None
    assert tv.dropbox_url("a b.pdf") == "https://www.dropbox.com/home/Dime%20%28Tax%29?preview=a%20b.pdf"
