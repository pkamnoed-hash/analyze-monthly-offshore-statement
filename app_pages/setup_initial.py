"""V5.2 -- Setup > Initial: app-wide settings in one page (password, Face ID,
USD->THB rate, language, system/backup). Most of it moved here from the sidebar."""

import datetime as dt

import pandas as pd
import streamlit as st

import cached_db
from app_pages.components import auth_ui
from core import db, fx_rates, thb
from core.backup import backup_turso_database_bytes
from core.version import current_app_version


def _ago(ts: pd.Timestamp) -> str:
    minutes = int((pd.Timestamp.now() - ts).total_seconds() // 60)
    if minutes < 1:
        return "just now"
    if minutes < 60:
        return f"{minutes} min ago"
    return f"{minutes // 60} h ago"


st.title("Initial")
st.caption("App-wide settings in one place.")

# --- Security -------------------------------------------------------------------
with st.container(border=True):
    st.subheader("Security")
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**Change password**")
        auth_ui.change_password_form()
    with right:
        st.markdown("**Face ID / Touch ID**")
        auth_ui.face_id_setup()

# --- USD -> THB -------------------------------------------------------------------
with st.container(border=True):
    st.subheader("USD → THB rate")
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**For the Dashboard (today's rate)**")
        settings = cached_db.cached_settings()
        rate, how, fetched_at = cached_db.thb_rate()
        live, _ = cached_db.cached_live_thb_rate()
        st.metric("Rate in use (THB per USD)", f"{rate:,.2f}")
        if how == thb.MODE_FIXED:
            st.caption("Fixed by you — used until you switch back to live.")
        elif how == thb.MODE_LIVE:
            st.caption(f"Live quote (yfinance) · refreshed {fetched_at:%d/%m/%Y %H:%M} ({_ago(fetched_at)})")
        else:
            st.caption(f"Live quote unavailable — using the default {thb.DEFAULT_RATE:.2f}.")

        modes = {thb.MODE_LIVE: "Live quote (auto)", thb.MODE_FIXED: "Fixed rate"}
        current = thb.MODE_FIXED if settings.get(thb.MODE_KEY) == thb.MODE_FIXED else thb.MODE_LIVE
        mode = st.radio("Rate mode", list(modes), index=list(modes).index(current),
                        format_func=modes.get, horizontal=True, key="thb_mode")
        if mode == thb.MODE_FIXED:
            default_fixed = float(settings.get(thb.FIXED_KEY) or live or thb.DEFAULT_RATE)
            fixed = st.number_input("Fixed rate", min_value=1.0, max_value=100.0,
                                    value=round(default_fixed, 2), step=0.1, format="%.2f")
            changed = current != thb.MODE_FIXED or settings.get(thb.FIXED_KEY) != str(fixed)
            if st.button("Save fixed rate", type="primary", disabled=not changed):
                db.set_setting(thb.FIXED_KEY, fixed)
                db.set_setting(thb.MODE_KEY, thb.MODE_FIXED)
                cached_db.invalidate_settings()
                st.rerun()
        else:
            if current != thb.MODE_LIVE:  # switched back from fixed: save at once
                db.set_setting(thb.MODE_KEY, thb.MODE_LIVE)
                cached_db.invalidate_settings()
                st.rerun()
            if st.button("Refresh rate now", help="Fetch a fresh quote now (normally cached for 1 hour)."):
                cached_db.cached_live_thb_rate.clear()
                st.rerun()

    with right:
        st.markdown("**For the Tax pages (BOT daily rates)**")
        st.caption("Tax uses the Bank of Thailand rate of each transaction's date — not today's rate.")
        rates = cached_db.cached_fx_rates()
        if rates.empty:
            st.caption("No BOT rates stored yet.")
            last = pd.Timestamp("2023-01-01") - pd.Timedelta(days=1)
        else:
            last = rates["rate_date"].max()
            st.dataframe(pd.DataFrame({
                "": ["Days stored", "Latest date", "Latest rate", "Source"],
                "Value": [f"{len(rates):,}", f"{last:%Y-%m-%d}", f"{rates['rate'].iloc[-1]:.4f}",
                          "Frankfurter (BOT data)"],
            }), hide_index=True, width="stretch")
        if st.button("Update BOT rates", help="Download the days after the latest stored date, up to today."):
            start = (last + pd.Timedelta(days=1)).date()
            if start > dt.date.today():
                st.info("Already up to date.")
            else:
                try:
                    with st.spinner("Downloading BOT rates..."):
                        rows = fx_rates.download_frankfurter(start.isoformat(), dt.date.today().isoformat())
                        if rows:
                            db.upsert_fx_rates(rows)
                    cached_db.cached_fx_rates.clear()
                    st.success(f"Added {len(rows)} day(s)." if rows else "No new rates published yet.")
                except Exception as e:  # network / provider down: say so, keep the page working
                    st.error(f"Couldn't download rates: {e}")

# --- Display ----------------------------------------------------------------------
with st.container(border=True):
    st.subheader("Display")
    st.radio("Language", ["English", "ไทย"], horizontal=True, disabled=True, key="language")
    st.caption("Coming in V5.3 — English stays the default; Thai will show years in B.E. (2568). "
               "Menu names and table headers stay in English.")

# --- System -----------------------------------------------------------------------
with st.container(border=True):
    st.subheader("System")
    env = st.secrets.get("APP_ENV", "prod")
    st.dataframe(pd.DataFrame({
        "": ["App version", "Environment"],
        "Value": [current_app_version(), "DEV" if env == "dev" else "PROD"],
    }), hide_index=True, width="content")
    st.markdown("**Database backup**")
    st.caption("Copies every table into one file you download. Read-only — nothing in the database changes.")
    # V4.14 (moved from the Dashboard sidebar): built on click so the file name carries the
    # time of the backup, then offered for download.
    if st.button("Backup DB"):
        with st.spinner("Backing up the database..."):
            st.session_state["db_backup"] = backup_turso_database_bytes(env_label=env)
    if "db_backup" in st.session_state:
        name, data, counts = st.session_state["db_backup"]
        st.caption(f"Backup ready: {len(counts)} tables, {sum(counts.values()):,} rows.")
        st.download_button("Download backup", data, file_name=name,
                           mime="application/octet-stream", on_click="ignore")
