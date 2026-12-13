"""V5.0 -- local-only harness for the Playwright tests in e2e/: the three Tax pages
without the login gate. Refuses to start unless .streamlit/secrets.toml says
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
]}).run()
