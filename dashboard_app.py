import os

from app_pages.components.i18n_ui import est as st

from app_pages.components import auth_ui
from app_pages.components.webauthn_login_component import webauthn_authenticate
from core import db
from core.auth import verify_password
from core.db import init_db
from core.version import current_app_version
from core.webauthn_auth import build_authentication_options, verify_authentication

st.set_page_config(page_title="Financial Summary Dashboard", layout="wide")

# core/db.py deliberately has no Streamlit import (see CLAUDE.md), so it reads its
# Turso connection details from the environment instead of st.secrets directly --
# bridge them here, before init_db() or any other core.db call happens below.
os.environ.setdefault("TURSO_DATABASE_URL", st.secrets["TURSO_DATABASE_URL"])
os.environ.setdefault("TURSO_AUTH_TOKEN", st.secrets["TURSO_AUTH_TOKEN"])


# v4.5 -- init_db() only needs to run once per browser session, not on every single
# rerun (every navigation/widget interaction re-executes this whole script). It was
# unconditional before, meaning every rerun paid a real Turso round trip per
# CREATE TABLE statement plus the reference_lines migration check -- one of three
# real causes behind the app's "always reloads" feeling (see docs/ROADMAP.md V4.5).
# A brand-new session still runs it exactly once, so a fresh deploy still initializes
# its schema correctly.
#
# v4.6 moved this above the login gate (it used to run only after authenticating) --
# the login page itself now needs to read webauthn_credentials (to decide whether to
# offer a biometric unlock button at all), which won't exist yet on a genuinely fresh
# database without this having run first, even for a not-yet-authenticated session.
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state["db_initialized"] = True

if not st.session_state.get("authenticated"):
    st.title("Financial Summary Dashboard")

    # v4.6 -- offered above the password form when at least one device is registered;
    # falls through to the password form below on any cancel/failure/error, which is
    # always rendered regardless -- never a dead end. Options are generated once per
    # unauthenticated session (not regenerated on every rerun of this block, e.g. a
    # failed password attempt), same reasoning as the registration expander, just
    # without needing an extra "start" click first -- unlike that sidebar expander,
    # this login page is only ever shown a handful of times per real session (once
    # per not-yet-authenticated visit), not on every navigation across the whole app,
    # so showing the button immediately is better UX with no real cost.
    registered = db.fetch_webauthn_credentials()
    if not registered.empty:
        if "webauthn_login_options" not in st.session_state:
            options_json, challenge = build_authentication_options(
                auth_ui.WEBAUTHN_RP_ID, registered["Credential Id"].tolist(),
            )
            st.session_state["webauthn_login_options"] = options_json
            st.session_state["webauthn_login_challenge"] = challenge

        result = webauthn_authenticate(st.session_state["webauthn_login_options"], key="webauthn_login_component")
        if result and result.get("status") == "success":
            cred_id = result["credential_json"]["id"]
            matching = registered[registered["Credential Id"] == cred_id]
            if matching.empty:
                st.warning("Unrecognized device -- use your password below.")
            else:
                row = matching.iloc[0]
                try:
                    new_sign_count = verify_authentication(
                        result["credential_json"], st.session_state["webauthn_login_challenge"],
                        auth_ui.WEBAUTHN_ORIGIN, auth_ui.WEBAUTHN_RP_ID, row["Public Key"], int(row["Sign Count"]),
                    )
                    db.update_webauthn_sign_count(cred_id, new_sign_count)
                    st.session_state["authenticated"] = True
                    st.session_state.pop("webauthn_login_options", None)
                    st.session_state.pop("webauthn_login_challenge", None)
                    st.rerun()
                except Exception:
                    st.warning("Biometric login failed to verify -- use your password below.")
        elif result and result.get("status") == "error":
            st.caption("Biometric login unavailable or cancelled -- use your password below.")
        st.divider()

    # st.form so pressing Enter in the password field submits -- a bare st.text_input +
    # st.button pair doesn't do this in Streamlit; Enter only commits the text_input's
    # own value, it doesn't trigger a separate button below it. Enter inside a form
    # triggers that form's submit button instead.
    with st.form("login_form"):
        pw = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")
    if submitted:
        if verify_password(pw, *auth_ui.effective_credential()):
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password.")
    st.stop()

if st.sidebar.button("Log out"):
    st.session_state["authenticated"] = False
    st.rerun()


pg = st.navigation({
    "Overview": [
        st.Page("app_pages/dashboard.py", title="Dashboard", default=True),
        st.Page("app_pages/monitor_stocks.py", title="Stock Monitor"),
        st.Page("app_pages/option_monitor.py", title="Option Monitor"),
    ],
    "Input": [
        st.Page("app_pages/record_trade.py", title="Record Trade"),
        st.Page("app_pages/record_dividend.py", title="Record Dividend"),
    ],
    "Tools": [
        st.Page("app_pages/reconciliation.py", title="Reconciliation"),
        st.Page("app_pages/allocation_type.py", title="Allocation Type"),
        # System Backup is hidden: it backs up the frozen pre-Turso data/portfolio.db, which
        # the app no longer reads. Use scripts/backup_turso.py (docs/BACKUP_AND_TESTING.md).
        st.Page("app_pages/rebalance.py", title="Rebalance & Reallocate"),
    ],
    "Analysis": [
        # Reachable both ways -- directly from the sidebar (shows its own symbol picker
        # when opened with no "symbol" query param, see app_pages/symbol_analysis.py) and
        # via the "view" cell on Monitor Stocks' Overall/Reference Lines/Highlight tabs
        # (st.switch_page(..., query_params={"symbol": ...}), which pre-selects a symbol
        # and skips the picker).
        st.Page("app_pages/symbol_analysis.py", title="Auto Trendline", url_path="symbol-analysis"),
        st.Page("app_pages/target_allocation.py", title="Target Allocation"),
        st.Page("app_pages/company_fundamentals.py", title="Company Fundamentals"),
    ],
    # V5.0 -- Thai foreign-stock tax (docs/ROADMAP.md "V5.0"). Appended after the
    # existing groups, as agreed in the V5 FE/BE list.
    "Tax": [
        st.Page("app_pages/tax_dashboard.py", title="Tax Dashboard", url_path="tax-dashboard"),
        st.Page("app_pages/tax_money_out.py", title="Money Out", url_path="tax-money-out"),
        st.Page("app_pages/tax_source_ledger.py", title="Source Ledger", url_path="tax-source-ledger"),
        st.Page("app_pages/tax_year.py", title="Tax Year", url_path="tax-year"),
    ],
    # V5.2 -- app-wide settings (password, Face ID, USD->THB rate, backup) moved out of
    # the sidebar into one page.
    "Setup": [
        st.Page("app_pages/setup_initial.py", title="Initial", url_path="initial"),
    ],
})
pg.run()

# Placed after pg.run() deliberately -- Streamlit renders the nav's page list as part of
# pg.run() executing, so anything appended to the sidebar after that call lands below it,
# at the bottom of the left menu.
st.sidebar.caption(f"Version {current_app_version()}")

# APP_ENV is an explicit, manually-set secret (not inferred from the Turso URL --
# safer to require stating it outright than to guess from a hostname pattern) --
# defaults to "prod" so existing secrets.toml files without this key still show the
# correct, safe default. Toggle this alongside TURSO_DATABASE_URL/TURSO_AUTH_TOKEN
# when switching environments (see docs/BACKUP_AND_TESTING.md).
# Solid background colors, not emoji -- emoji circle colors (🟢/🟡) render too
# similarly to reliably tell apart at a glance, which defeats the point of this label.
_app_env = st.secrets.get("APP_ENV", "prod")
_env_color = "#2e7d32" if _app_env == "dev" else "#c62828"  # green=dev (safe), red=prod (caution)
_env_label = "DEV" if _app_env == "dev" else "PROD"
st.sidebar.markdown(
    f"<span style='background-color:{_env_color};color:white;padding:2px 10px;"
    f"border-radius:4px;font-size:0.85em;font-weight:600;'>{_env_label} environment</span>",
    unsafe_allow_html=True,
)
