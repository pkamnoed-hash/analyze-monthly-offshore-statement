"""V5.0 -- Playwright end-to-end tests for the Tax pages (dev database only).

Runs against e2e/tax_harness.py (the three Tax pages without the login gate). The
fixture starts it on port 8599 unless something already listens there. Not part of
the default `pytest` run (pytest.ini testpaths = tests); run explicitly:

    .venv_dashboard\\Scripts\\python.exe -m pytest e2e            # headless
    .venv_dashboard\\Scripts\\python.exe -m pytest e2e --headed --slowmo 400

The save/delete test writes one money-out row to the dev DB and deletes it again.
"""

import os
import socket
import subprocess
import sys
import time

import pytest
from playwright.sync_api import Page, expect

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8599
BASE = f"http://localhost:{PORT}"
LOAD = 120_000  # first load builds every lot from the dev DB


def _listening() -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PORT)) == 0


@pytest.fixture(scope="session", autouse=True)
def harness():
    proc = None
    if not _listening():
        proc = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", os.path.join("e2e", "tax_harness.py"),
             "--server.port", str(PORT), "--server.headless", "true"],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        for _ in range(60):
            if _listening():
                break
            time.sleep(1)
    yield
    if proc:
        proc.terminate()


def _metric(page: Page, label: str):
    return page.locator("[data-testid=stMetric]").filter(has_text=label).locator("[data-testid=stMetricValue]")


def _no_exception(page: Page):
    expect(page.locator("[data-testid=stException]")).to_have_count(0)


def test_dashboard_shows_cards_and_links_to_review(page: Page):
    page.goto(BASE)
    expect(_metric(page, "เงินต้นคงเหลือ")).to_be_visible(timeout=LOAD)
    expect(_metric(page, "โอนกลับไทยแล้ว")).to_contain_text("$")
    _no_exception(page)
    # the harness renders this as a plain link (opens a new tab), so follow its address
    href = page.get_by_role("link", name="ดูรายการรอตรวจสอบ →").get_attribute("href")
    page.goto(BASE + href)
    expect(page.get_by_role("heading", name="Source Ledger — ก้อนเงิน")).to_be_visible(timeout=LOAD)


def _fill_money_out(page: Page, date: str, amount: str):
    page.goto(f"{BASE}/tax-money-out")
    expect(page.get_by_role("heading", name="Money Out — บันทึกเงินออก")).to_be_visible(timeout=LOAD)
    date_box = page.locator("[data-testid=stDateInput] input").first
    date_box.fill(date)
    date_box.press("Enter")
    amount_box = page.get_by_label("ยอดเงิน (USD)")
    amount_box.fill(amount)
    amount_box.press("Enter")


def test_money_out_proposes_allocation_and_rules_change_it(page: Page):
    _fill_money_out(page, "2024/05/03", "480")
    expect(_metric(page, "ยอดตัดรวม")).to_have_text("480.00 / 480.00", timeout=LOAD)
    expect(page.get_by_role("button", name="บันทึกเงินออก")).to_be_enabled()
    page.get_by_text("กำไรเก่าสุดก่อน").click()
    expect(_metric(page, "ยอดตัดรวม")).to_have_text("480.00 / 480.00", timeout=LOAD)
    expect(_metric(page, "ต้องยื่น")).not_to_have_text("$0.00")
    _no_exception(page)


def test_money_out_manual_with_nothing_picked_cannot_save(page: Page):
    _fill_money_out(page, "2024/05/03", "480")
    expect(_metric(page, "ยอดตัดรวม")).to_have_text("480.00 / 480.00", timeout=LOAD)
    page.get_by_text("เลือกเอง", exact=True).click()
    expect(page.get_by_text("บันทึกไม่ได้")).to_be_visible(timeout=LOAD)
    expect(page.get_by_role("button", name="บันทึกเงินออก")).to_be_disabled()


def test_money_out_save_then_delete_returns_the_amount(page: Page):
    _fill_money_out(page, "2024/05/03", "480")
    expect(_metric(page, "ยอดตัดรวม")).to_have_text("480.00 / 480.00", timeout=LOAD)
    note = page.get_by_label("บัญชีปลายทางในไทย (ไม่บังคับ) / หมายเหตุ")
    note.fill("E2E TEST — deleted by the test")
    note.press("Enter")  # commit the field first: a click during the rerun it triggers is lost
    page.wait_for_timeout(2000)
    page.get_by_role("button", name="บันทึกเงินออก").click()
    delete = page.get_by_role("button", name="ลบ", exact=True)
    expect(delete).to_have_count(1, timeout=LOAD)
    delete.click()
    page.get_by_role("button", name="ยืนยันลบ").click()
    expect(page.get_by_text("ยังไม่มีการบันทึกเงินออก")).to_be_visible(timeout=LOAD)


def test_source_ledger_row_opens_trace_panel(page: Page):
    page.goto(f"{BASE}/tax-source-ledger")
    expect(page.get_by_role("heading", name="Source Ledger — ก้อนเงิน")).to_be_visible(timeout=LOAD)
    page.get_by_text("รวมกลุ่มตามเดือน", exact=True).click()
    grid = page.locator("[data-testid=stDataFrame]").first
    expect(grid).to_be_visible(timeout=LOAD)
    page.wait_for_timeout(3000)  # the grid re-renders with one row per lot
    box = grid.bounding_box()
    page.mouse.click(box["x"] + 18, box["y"] + 55)  # selection cell of the first data row
    expect(page.get_by_text("ย้อนรอยก้อนเงิน")).to_be_visible(timeout=LOAD)
    _no_exception(page)
