import sqlite3

import pandas as pd
import pytest

from core import db, tax_ledger


def _income(rows):
    df = pd.DataFrame(rows, columns=["Trade Date", "Entry Type", "Symbol", "Net Amt"])
    df["Trade Date"] = pd.to_datetime(df["Trade Date"])
    return df


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    db.init_db(conn=c)
    yield c
    c.close()


class TestGrossWithholdingFromIncome:
    def test_pairs_dividend_with_its_nra_line(self):
        out = tax_ledger.gross_withholding_from_income(_income([
            ("2025-06-30", "Dividends", "SCHD", 1.91),
            ("2025-06-30", "Div. Adj(NRA Withheld)", "SCHD", -0.28),
        ]))
        assert len(out) == 1
        r = out.iloc[0]
        assert (r.symbol, r.gross_amount, r.withholding_tax, r.net_amount) == ("SCHD", 1.91, 0.28, 1.63)

    def test_no_withholding_line_means_zero(self):
        out = tax_ledger.gross_withholding_from_income(_income([("2025-06-30", "Dividends", "VTI", 2.0)]))
        assert out.iloc[0].withholding_tax == 0.0

    def test_interest_rows_are_ignored(self):
        out = tax_ledger.gross_withholding_from_income(_income([("2025-06-30", "Credit/Margin Interest", None, 0.5)]))
        assert out.empty


class TestPlanDividendGrossBackfill:
    INCOME = [
        ("2025-06-30", "Dividends", "SCHD", 1.91),
        ("2025-06-30", "Div. Adj(NRA Withheld)", "SCHD", -0.28),
    ]

    def _db(self, conn):
        return db._read_sql(conn, "SELECT * FROM dividends")

    def test_matching_dividend_gets_gross_and_withholding(self, conn):
        db.insert_dividend(trade_date="2025-06-30", entry_type="Dividend", net_amount=1.63, symbol="SCHD", conn=conn)
        plan = tax_ledger.plan_dividend_gross_backfill(self._db(conn), _income(self.INCOME))
        assert plan["updates"] == [(1, 1.91, 0.28)]
        assert plan["unmatched"].empty

    def test_net_mismatch_is_left_unmatched_not_guessed(self, conn):
        db.insert_dividend(trade_date="2025-06-30", entry_type="Dividend", net_amount=9.99, symbol="SCHD", conn=conn)
        plan = tax_ledger.plan_dividend_gross_backfill(self._db(conn), _income(self.INCOME))
        assert plan["updates"] == []
        assert list(plan["unmatched"]["id"]) == [1]

    def test_interest_is_gross_equals_net(self, conn):
        db.insert_dividend(trade_date="2025-06-30", entry_type="Interest", net_amount=0.42, conn=conn)
        plan = tax_ledger.plan_dividend_gross_backfill(self._db(conn), _income([]))
        assert plan["updates"] == [(1, 0.42, 0.0)]

    def test_capital_distribution_is_never_guessed(self, conn):
        db.insert_dividend(trade_date="2025-06-30", entry_type="Capital Distribution", net_amount=1.63, symbol="SCHD", conn=conn)
        plan = tax_ledger.plan_dividend_gross_backfill(self._db(conn), _income(self.INCOME))
        assert plan["updates"] == []

    def test_rows_that_already_have_gross_are_skipped(self, conn):
        db.insert_dividend(trade_date="2025-06-30", entry_type="Dividend", net_amount=1.63, symbol="SCHD",
                           gross_amount=1.91, withholding_tax=0.28, conn=conn)
        plan = tax_ledger.plan_dividend_gross_backfill(self._db(conn), _income(self.INCOME))
        assert plan["updates"] == []


class TestDividendGrossColumns:
    def test_migration_adds_columns_to_an_old_table(self):
        c = sqlite3.connect(":memory:")
        c.execute(
            "CREATE TABLE dividends (id INTEGER PRIMARY KEY AUTOINCREMENT, trade_date TEXT NOT NULL, symbol TEXT,"
            " entry_type TEXT NOT NULL, net_amount REAL NOT NULL, source TEXT NOT NULL DEFAULT 'manual',"
            " reconciled_month TEXT, notes TEXT, created_at TEXT NOT NULL DEFAULT (datetime('now')))"
        )
        c.execute("INSERT INTO dividends (trade_date, symbol, entry_type, net_amount) VALUES ('2025-01-01','A','Dividend',1)")
        db.init_db(conn=c)
        db.init_db(conn=c)  # idempotent
        cols = {r[1] for r in c.execute("PRAGMA table_info(dividends)")}
        assert {"gross_amount", "withholding_tax"} <= cols
        assert c.execute("SELECT gross_amount FROM dividends").fetchone()[0] is None

    def test_update_only_fills_null_rows(self, conn):
        db.insert_dividend(trade_date="2025-06-30", entry_type="Dividend", net_amount=1.63, symbol="SCHD", conn=conn)
        db.insert_dividend(trade_date="2025-07-30", entry_type="Dividend", net_amount=1.0, symbol="HDV",
                           gross_amount=1.2, withholding_tax=0.2, conn=conn)
        changed = db.update_dividend_gross_withholding([(1, 1.91, 0.28), (2, 99.0, 99.0)], conn=conn)
        assert changed == 1
        rows = conn.execute("SELECT gross_amount, withholding_tax FROM dividends ORDER BY id").fetchall()
        assert rows == [(1.91, 0.28), (1.2, 0.2)]

    def test_record_dividend_batch_stores_gross_and_withholding(self, conn):
        from core.dividend_entry import record_dividend_batch
        record_dividend_batch([{"trade_date": "2026-10-01", "entry_type": "Dividend", "symbol": "HDV",
                                "gross_amount": 2.45, "withholding_tax": 0.36}], conn=conn)
        row = conn.execute("SELECT net_amount, gross_amount, withholding_tax FROM dividends").fetchone()
        assert row == (2.09, 2.45, 0.36)


def _trades(rows):
    df = pd.DataFrame(rows, columns=["id", "Trade Date", "Entry Type", "Side", "Symbol", "Quantity", "Price", "Amount", "Commission"])
    df["Trade Date"] = pd.to_datetime(df["Trade Date"])
    df["Month"] = df["Trade Date"].dt.to_period("M").dt.to_timestamp()
    return df


class TestFifoLotMatches:
    # Handbook 4.2: buy 500 @15, buy 500 @10, sell 600 @20 -> FIFO gain 3,500 USD.
    HANDBOOK = [
        (1, "2025-01-10", "Trade Entry", "buy", "XYZ", 500, 15, -7500, 0),
        (2, "2025-03-20", "Trade Entry", "buy", "XYZ", 500, 10, -5000, 0),
        (3, "2025-04-30", "Trade Entry", "sell", "XYZ", -600, 20, 12000, 0),
    ]

    def test_handbook_example_gain_is_3500_split_across_two_buy_lots(self):
        from core.calculations import compute_fifo_lot_matches
        m = compute_fifo_lot_matches(_trades(self.HANDBOOK))
        assert list(m["Buy Id"]) == [1.0, 2.0]
        assert list(m["Quantity"]) == [500, 100]
        assert list(m["Cost"]) == [7500, 1000]
        assert m["Realized P/L"].sum() == pytest.approx(3500)
        assert set(m["Sell Id"]) == {3.0}

    def test_pieces_sum_to_compute_fifo_realized_pl_per_sell(self):
        from core.calculations import compute_fifo_lot_matches, compute_fifo_realized_pl
        rows = self.HANDBOOK + [
            (4, "2025-05-02", "Trade Entry", "sell", "XYZ", -400, 9, 3600, 1.5),
            (5, "2025-05-03", "Trade Entry", "buy", "ABC", 10, 100, -1000, 1),
            (6, "2025-06-03", "Trade Entry", "sell", "ABC", -4, 90, 360, 1),
        ]
        t = _trades(rows)
        per_sell = compute_fifo_lot_matches(t).groupby("Sell Id")["Realized P/L"].sum()
        realized = compute_fifo_realized_pl(t).set_index("id")["Realized P/L"]
        pd.testing.assert_series_equal(per_sell.sort_index(), realized.sort_index(), check_names=False)

    def test_existing_fifo_results_unchanged_on_real_seed_shape(self):
        from core.calculations import compute_current_positions, compute_fifo_realized_pl
        t = _trades(self.HANDBOOK)
        assert compute_fifo_realized_pl(t)["Realized P/L"].tolist() == [3500]
        pos = compute_current_positions(t)
        assert pos.iloc[0]["Quantity"] == 400 and pos.iloc[0]["Avg Cost"] == 10

    def test_sell_with_no_open_lot_gets_an_empty_buy_id(self):
        from core.calculations import compute_fifo_lot_matches
        m = compute_fifo_lot_matches(_trades([(9, "2025-01-10", "Trade Entry", "sell", "Q", -5, 2, 10, 0)]))
        assert m["Buy Id"].isna().all() and m["Realized P/L"].sum() == 10


class TestCashMovements:
    SHEET = pd.DataFrame([
        ("2023-01", "01/03/2023", "Journal Entry(Cash)", "ID: b4729546-67b3-483d-8c77-152913c7a89a - STKSWI20230103054511111950", 14.53, 947159514),
        ("2024-05", "05/20/2024", "Journal Entry(Cash)", "ID: 11111111-2222-3333-4444-555555555555 - STKSWO20240520000000000001", -250.0, 947159514),
        ("2025-03", "03/10/2025", "Journal Entry(Cash)", "NRA withholding refund - Income Reallocation", 415.79, 947159514),
        ("2025-04", "04/11/2025", "Journal Entry(Cash)", "Price Improvement Credit for SPCX trades placed on 2025-04-10", 0.23, 947159514),
    ], columns=["Month", "Trade Date", "Entry Type", "Description", "Net Amt", "Account No"])

    def test_kinds_and_masking(self):
        rows = tax_ledger.cash_movements_from_xlsx(self.SHEET)
        assert [r["kind"] for r in rows] == ["deposit", "withdrawal", "wht_refund", "credit"]
        assert rows[0]["ref_code"].startswith("STKSWI") and rows[0]["trade_date"] == "2023-01-03"
        assert all(r["account_last4"] == "9514" for r in rows)
        assert rows[0]["external_id"] == "b4729546-67b3-483d-8c77-152913c7a89a"

    def test_unknown_text_is_other_not_principal(self):
        assert tax_ledger.classify_cash_movement("Something new", 5.0) == ("other", None)

    def test_reimport_adds_nothing(self, conn):
        rows = tax_ledger.cash_movements_from_xlsx(self.SHEET)
        assert db.insert_cash_movements(rows, conn=conn) == 4
        assert db.insert_cash_movements(rows, conn=conn) == 0
        assert len(db.fetch_cash_movements(conn=conn)) == 4
