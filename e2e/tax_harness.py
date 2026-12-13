"""V5.0 -- local-only harness for the Playwright tests in e2e/: the Tax pages (plus,
since V5.2, the Dashboard and Setup > Initial) without the login gate. Refuses to start unless .streamlit/secrets.toml says
APP_ENV = "dev", so it can never expose production data. Not used by the real app
(dashboard_app.py stays the only entry point).

    .venv_dashboard\\Scripts\\python.exe -m streamlit run e2e/tax_harness.py --server.port 8599
"""
import os
import sys

import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

if st.secrets.get("APP_ENV") != "dev":
    st.error("e2e harness runs on the dev database only")
    st.stop()

st.navigation({"Tax": [
    st.Page(os.path.join(ROOT, "app_pages", "tax_dashboard.py"), title="Tax Dashboard", url_path="tax-dashboard"),
    st.Page(os.path.join(ROOT, "app_pages", "tax_money_out.py"), title="Money Out", url_path="tax-money-out"),
    st.Page(os.path.join(ROOT, "app_pages", "tax_source_ledger.py"), title="Source Ledger", url_path="tax-source-ledger"),
    st.Page(os.path.join(ROOT, "app_pages", "tax_year.py"), title="Tax Year", url_path="tax-year"),
], "Overview": [
    st.Page(os.path.join(ROOT, "app_pages", "dashboard.py"), title="Dashboard", url_path="dashboard"),
    st.Page(os.path.join(ROOT, "app_pages", "monitor_stocks.py"), title="Stock Monitor", url_path="monitor-stocks"),
    st.Page(os.path.join(ROOT, "app_pages", "option_monitor.py"), title="Option Monitor", url_path="option-monitor"),
], "Input": [
    st.Page(os.path.join(ROOT, "app_pages", "record_trade.py"), title="Record Trade", url_path="record-trade"),
    st.Page(os.path.join(ROOT, "app_pages", "record_dividend.py"), title="Record Dividend", url_path="record-dividend"),
], "Tools": [
    st.Page(os.path.join(ROOT, "app_pages", "rebalance.py"), title="Rebalance", url_path="rebalance"),
    st.Page(os.path.join(ROOT, "app_pages", "target_allocation.py"), title="Target Allocation", url_path="target-allocation"),
    st.Page(os.path.join(ROOT, "app_pages", "reconciliation.py"), title="Reconciliation", url_path="reconciliation"),
    st.Page(os.path.join(ROOT, "app_pages", "allocation_type.py"), title="Allocation Type", url_path="allocation-type"),
    st.Page(os.path.join(ROOT, "app_pages", "symbol_analysis.py"), title="Auto Trendline", url_path="symbol-analysis"),
    st.Page(os.path.join(ROOT, "app_pages", "company_fundamentals.py"), title="Company Fundamentals", url_path="company-fundamentals"),
], "Setup": [
    st.Page(os.path.join(ROOT, "app_pages", "setup_initial.py"), title="Initial", url_path="initial"),
]}).run()
