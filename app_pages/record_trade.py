import pandas as pd
import streamlit as st

import cached_db
from app_pages.components.i18n_ui import t
from app_pages.components.thb_ui import md, money
from core import calculations, db, market_data, slip_parser, target_allocation


def render_trade_form(symbol, side, quantity, price, trade_date, prefill=None, form_key="manual_trade", oversell_blocked=False):
    """Renders the remaining trade entry fields (fees, order info).
    Trade Date/Symbol/Side/Quantity/Price are all captured outside this
    function (before it's called) so the live position lookup and
    sell-P/L preview can react to them -- st.form only reruns on submit,
    which would make that impossible if they were inside, and it also
    lets Trade Date sit in the same shared top row as Symbol rather than
    inside either tab's own form. Pre-filled if `prefill` is given (used
    by the Upload Slip confirm step; the caller is responsible for
    prefilling the outer Trade Date/Symbol/Side/Quantity/Price widgets
    too, since this function no longer renders them). `oversell_blocked`
    is computed by the caller from the shared position lookup -- True
    when this is a sell exceeding current holdings and the user hasn't
    ticked the confirmation checkbox shown above the tabs; blocks the
    save the same way for both Upload Slip and Manual Entry, since both
    call this function. Returns the collected field dict on a valid
    submit, else None."""
    prefill = prefill or {}
    # Order details and fees are collapsed by default -- most trades don't need them. The
    # section opens by itself when a parsed slip already filled in a fee, so nothing it
    # read is hidden. border=False keeps the Save button outside a boxed frame; it must
    # still sit inside the form for Streamlit to submit it.
    has_prefilled_fee = any(prefill.get(k) for k in ("commission_fee", "vat", "reserved_fee", "fee_rebate"))
    with st.form(form_key, clear_on_submit=True, border=False):
        with st.expander(t("Order details & fees (optional)"), expanded=has_prefilled_fee):
            col1, col2 = st.columns(2)
            with col1:
                order_type = st.text_input(t("Order Type (optional)"), value=prefill.get("order_type", "") or "")
                order_id = st.text_input(t("Order ID (optional)"), value=prefill.get("order_id", "") or "")
            with col2:
                # value=None (blank) when there's no prefill, same reasoning as
                # Quantity/Executed Price above -- but a real (even zero) prefilled value
                # from a parsed slip still shows pre-filled, since that's meant to be
                # reviewed/confirmed, not retyped.
                commission_fee = st.number_input(
                    "Commission Fee", min_value=0.0, value=prefill.get("commission_fee") or None,
                    placeholder="0.0000", format="%.4f",
                ) or 0.0
                vat = st.number_input(
                    "VAT", min_value=0.0, value=prefill.get("vat") or None, placeholder="0.0000", format="%.4f",
                ) or 0.0
                reserved_fee = st.number_input(
                    t("Reserved Fee (SEC+TAF, sell only)"), min_value=0.0,
                    value=prefill.get("reserved_fee") or None, placeholder="0.0000", format="%.4f",
                ) or 0.0
                fee_rebate = st.number_input(
                    t("Fee Rebate (coupon, sell only)"), min_value=0.0,
                    value=prefill.get("fee_rebate") or None, placeholder="0.0000", format="%.4f",
                ) or 0.0

            st.caption(t("Net commission to be recorded: {amount}", amount=f"${db.compute_net_commission(commission_fee, vat, reserved_fee, fee_rebate):,.4f}"))
        submitted = st.form_submit_button(t("Save Trade"))

    if not submitted:
        return None
    if not symbol:
        st.error(t("Symbol is required."))
        return None
    if quantity <= 0:
        st.error(t("Quantity must be greater than 0."))
        return None
    if price <= 0:
        st.error(t("Price must be greater than 0."))
        return None
    if oversell_blocked:
        st.error(t("This sells more than you currently hold -- tick the confirmation checkbox above before saving."))
        return None

    return {
        "trade_date": trade_date.strftime("%Y-%m-%d"),
        "side": side.lower(),
        "symbol": symbol,
        "quantity": quantity,
        "price": price,
        "commission_fee": commission_fee,
        "vat": vat,
        "reserved_fee": reserved_fee,
        "fee_rebate": fee_rebate,
        "order_type": order_type or None,
        "order_id": order_id or None,
    }


def slip_to_prefill(parsed: slip_parser.ParsedSlip) -> dict:
    """Maps a ParsedSlip's fee/order fields onto render_trade_form's prefill
    keys. Trade Date/Symbol/Side/Quantity/Price are handled separately by
    the caller -- they're set into the shared outer widgets' session_state
    (see _handle_parse_slip), not passed through this dict, since
    render_trade_form no longer renders any of them."""
    return {
        "commission_fee": parsed.commission_fee,
        "vat": parsed.vat,
        "reserved_fee": parsed.reserved_fee,
        "fee_rebate": parsed.fee_rebate,
        "order_type": parsed.order_type,
        "order_id": parsed.order_id,
    }


def _handle_parse_slip():
    """on_click callback for the Parse Slip button -- runs *before* the script
    reruns top-to-bottom, so it's safe to write into the shared
    Trade Date/Symbol/Side/Quantity/Price widgets' session_state here. Doing
    this same assignment inline in the tab body (after those widgets have
    already been instantiated earlier in the same run) raises
    StreamlitAPIException("cannot be modified after the widget ... is
    instantiated") -- confirmed by hitting it during Step 5's real browser
    test. Errors/spinners can't reliably render from inside a callback, so
    status is stashed in session_state and drawn during the normal script
    body below instead."""
    uploaded = st.session_state.get("slip_uploader")
    if uploaded is None:
        return
    api_key = st.secrets.get("ANTHROPIC_API_KEY")
    if not api_key:
        st.session_state["slip_parse_error"] = t("No ANTHROPIC_API_KEY configured in .streamlit/secrets.toml -- add one, or use Manual Entry instead.")
        return
    try:
        parsed = slip_parser.parse_slip_image(uploaded.getvalue(), uploaded.type, api_key=api_key)
    except Exception as e:
        st.session_state["slip_parse_error"] = t("Couldn't parse this slip: {error}. Try Manual Entry instead.", error=e)
        return

    st.session_state["slip_parse_error"] = None
    st.session_state["record_trade_symbol"] = parsed.symbol
    st.session_state["record_trade_side"] = "Buy" if parsed.side == "buy" else "Sell"
    st.session_state["record_trade_quantity"] = float(parsed.quantity)
    st.session_state["record_trade_price"] = float(parsed.price)
    # Some slip screenshots don't show a date (e.g. cropped before the Completion date
    # section) -- left untouched in that case so Trade Date's own default (today,
    # editable) applies instead of crashing on an empty string.
    if parsed.trade_date:
        try:
            st.session_state["record_trade_date"] = pd.to_datetime(parsed.trade_date).date()
        except (ValueError, TypeError):
            pass
    st.session_state["parsed_slip"] = parsed


# DB-first price fetch, same pattern as monitor_stocks.py/target_allocation.py/rebalance.py,
# duplicated locally per this app's established per-page convention -- needed only for the
# whole-portfolio Target Status/Trade $ hints below (Actual % has to be relative to total
# portfolio value, which isn't computable without knowing every holding's current price).
# Read-only, no live-refresh variant -- a secondary reminder here, not this page's core data;
# it picks up whatever any other page's own "Refresh now" has most recently captured.
# V4.21 -- gained a 5-minute ttl (same precedent as cached_fetch_trades/
# cached_fetch_dividends, V4.19.1) so a new VPS cron script's once-daily write to
# market_profile_cache (mcp_server/refresh_market_profile.py) surfaces here too,
# not just on a page that has its own "Refresh now" button.
@st.cache_data(ttl=300)
def _cached_read_stock_profile_from_db(symbols: list[str]) -> pd.DataFrame:
    cached = db.fetch_market_profile_cache()
    cached_symbols = set(cached["Symbol"]) if not cached.empty else set()
    missing = [s for s in symbols if s not in cached_symbols]
    if missing:
        live_missing = market_data.fetch_stock_profile(missing)
        successful = live_missing[live_missing["Latest Price"].notna()]
        if not successful.empty:
            db.save_market_profile_cache(successful.to_dict("records"))
        cached = db.fetch_market_profile_cache()
    return cached[cached["Symbol"].isin(symbols)]


def _clear_outer_trade_widgets():
    """Resets the shared Trade Date/Symbol/Side/Quantity/Executed Price widgets after a
    successful save, so the form is ready for a fresh entry immediately. These live
    outside st.form (for live position-lookup/sell-preview reactivity -- see
    render_trade_form's docstring), so clear_on_submit=True, which only covers the
    form's own Order Type/Order ID/fee fields, never reaches them on its own."""
    for key in (
        "record_trade_date", "record_trade_symbol", "record_trade_side",
        "record_trade_quantity", "record_trade_price",
    ):
        st.session_state.pop(key, None)


st.title("Record Trade")

# Fetched once, reused for the position lookup, the sell preview, the trade
# form's context, and the Recent Trades list below -- always the full history
# (seed + manual + slip), since a current position is a right-now snapshot,
# not duration-scoped.
db_trades = cached_db.cached_fetch_trades()

# v4.8 -- Target Allocation hints: reuses core/target_allocation.py's own pipeline, same as
# monitor_stocks.py/rebalance.py's own copies of this block (see rebalance.py's comment for
# the full reasoning). Computed once, unconditionally, against the WHOLE portfolio -- feeds
# both an existing symbol's live Actual/Target/Status/Action/Trade $ reminder below, and a
# new symbol's suggested Trade $ (against the same total portfolio value), so both numbers
# agree with what Analysis -> Target Allocation itself would show. v4.9 --
# compute_full_target_status() replaces the old compute_actual_weights()+
# compute_stock_target_status() pair -- see monitor_stocks.py's matching comment. Also keeps
# `sector_status` (not just the final stock-level `ta_status`), needed below to scale a
# brand-new symbol's own suggested-$ hint through its Sector's effective %.
all_positions = calculations.compute_current_positions(db_trades)
all_profile = _cached_read_stock_profile_from_db(all_positions["Symbol"].tolist())
category_status, sector_status, ta_status = target_allocation.compute_full_target_status(
    db_trades, all_profile, cached_db.cached_fetch_symbol_types(),
    cached_db.cached_fetch_target_categories(), cached_db.cached_fetch_target_sectors(),
    cached_db.cached_fetch_target_allocations(),
)
portfolio_total_value = category_status["Current Value"].sum()
ta_status.loc[ta_status["Status"] == "Hit Target", "Trade $"] = None
ta_status["Target Status"] = ta_status["Status"].str.replace(" Target", "", regex=False)
ta_status = ta_status.rename(columns={"Action": "Rebalance Action"})

# Shared across both tabs, and rendered outside any form so they rerun
# immediately on each change -- a form only reruns on submit, which would make
# a live position lookup / sell preview impossible. Manual Entry types into
# these directly; Upload Slip pre-fills them (via session_state) once a slip
# is parsed, so the same position lookup / sell preview applies to both paths.
# Trade Date lives here too (not inside either tab's own form) so it renders
# in this same top row, ahead of Symbol.
# Sourced from trade history so re-trading something you've held before is a pick, not
# a retype -- accept_new_options=True still lets a genuinely new symbol be typed in,
# unlike the Record Dividend grid's SelectboxColumn, which has no such escape hatch.
known_symbols = sorted(db_trades["Symbol"].dropna().unique().tolist())

oc0, oc1, oc2, oc3, oc4 = st.columns(5)
with oc0:
    trade_date = st.date_input(
        t("Trade Date"), value=pd.Timestamp.today().date(), key="record_trade_date",
    )
with oc1:
    symbol = st.selectbox(
        "Symbol", options=known_symbols, index=None, accept_new_options=True,
        placeholder=t("e.g. NVDY"), key="record_trade_symbol",
    )
    symbol = (symbol or "").strip().upper()
with oc2:
    side = st.selectbox(t("Side"), ["Buy", "Sell"], key="record_trade_side", format_func=t)
with oc3:
    # value=None (blank) instead of the min_value default of 0.0 -- typing a real
    # quantity then doesn't require backspacing a pre-filled "0.000000" first.
    quantity = st.number_input(
        t("Quantity"), min_value=0.0, value=None, placeholder="0.000000", format="%.6f", key="record_trade_quantity"
    ) or 0.0
with oc4:
    price = st.number_input(
        t("Executed Price"), min_value=0.0, value=None, placeholder="0.0000", format="%.4f", key="record_trade_price"
    ) or 0.0

# Only ever shown for a symbol that's never appeared in trades before -- an existing
# symbol (even one still sitting in "Others" from the one-time backfill) is never
# re-prompted here; that's Tools -> Allocation Type's job. Keyed by symbol so switching
# to a different new symbol before submitting doesn't carry over a stale selection --
# same reasoning as the confirm_oversell checkbox above.
is_new_symbol = bool(symbol) and symbol not in known_symbols
allocation_type = "Others"
target_pct_input = 0.0
if is_new_symbol:
    nc0, nc1 = st.columns(2)
    with nc0:
        allocation_type = st.selectbox(
            t("Allocation Type (first trade of this symbol)"), ["Others", "Dividend", "Growth"],
            index=0, format_func=t, key=f"record_trade_allocation_type_{symbol}",
            help=t("Optional -- classify Dividend/Growth now, or leave as Others and set it later under Tools -> Allocation Type."),
        )
    with nc1:
        target_pct_input = st.number_input(
            t("Target % of Sector (optional)"), min_value=0.0, max_value=100.0, value=0.0, step=0.5,
            key=f"record_trade_target_pct_{symbol}",
            help=t("Optional -- this stock's share of its own Sector's target, not of your whole portfolio (v4.9: targets are now relative to their parent level). Set now, or leave blank and set it later under Analysis -> Target Allocation."),
        )
    # A brand-new symbol has no Actual % yet (nothing held), so Status/Action would just
    # trivially read Short/Buy More no matter what -- not useful. What IS useful: how much
    # to actually buy to hit the target just typed above. v4.9 -- the typed % is now "% of
    # this stock's own Sector," so reaching a whole-portfolio $ figure needs that Sector's
    # own effective % too: fetch the new symbol's own profile (DB-first, live fallback --
    # same helper this page already uses for the whole portfolio) purely to read its Sector/
    # Industry classification, then look that Sector up in `sector_status`. Uses YOUR entered
    # Executed Price for the share count, not a live fetch -- there's no cached price for a
    # symbol that's never been held, and you're about to type one in anyway.
    if target_pct_input > 0:
        new_symbol_profile = _cached_read_stock_profile_from_db([symbol])
        new_symbol_sector = None
        if not new_symbol_profile.empty:
            prow = new_symbol_profile.iloc[0]
            new_symbol_sector = prow["Sector"] if prow["Quote Type"] == "EQUITY" else prow["Industry"]
        if new_symbol_sector is None or pd.isna(new_symbol_sector):
            st.caption(
    t("💡 Couldn't determine {symbol}'s sector yet, so its effective target can't be estimated here -- it'll compute correctly on Analysis -> Target Allocation once this trade is saved and its profile is captured.", symbol=symbol)
            )
        else:
            sector_match = sector_status[
                (sector_status["Category"] == allocation_type) & (sector_status["Sector"] == new_symbol_sector)
            ]
            sector_effective_pct = float(sector_match.iloc[0]["Target %"]) if not sector_match.empty else 0.0
            if sector_effective_pct == 0.0:
                st.caption(
                    t("💡 {sector}'s own target isn't set yet (Analysis -> Target Allocation, Section 2) -- until it is, this stock's effective target is $0 regardless of the % above (targets apply top-down).", sector=new_symbol_sector)
                )
            else:
                suggested_dollars = target_pct_input / 100 * sector_effective_pct / 100 * portfolio_total_value
                if price > 0:
                    st.caption(md(t(
                        "💡 To hit a {pct} target of {sector}: ≈ {amount} ≈ {shares} shares at your entered price of {price}",
                        pct=f"{target_pct_input:.1f}%", sector=new_symbol_sector, amount=money(suggested_dollars),
                        shares=f"{suggested_dollars / price:g}", price=f"${price:,.4f}",
                    )))
                else:
                    st.caption(md(t(
                        "💡 To hit a {pct} target of {sector}: ≈ {amount}",
                        pct=f"{target_pct_input:.1f}%", sector=new_symbol_sector, amount=money(suggested_dollars),
                    )))
elif symbol:
    # Full Actual/Target/Status/Action/Trade $ reminder -- same pipeline Monitor Stocks and
    # Rebalance & Reallocate show elsewhere, reused here so you can see it right before
    # deciding to buy more or sell. Suppressed entirely for a symbol with no (effective)
    # target set (the common case) -- Status/Action would otherwise just trivially read
    # Hit/Hold for most untargeted holdings, not useful noise on every trade. Also empty
    # (silently) for a symbol that's fully sold out -- ta_status only covers currently-held
    # symbols, same as the position lookup below.
    target_match = ta_status[ta_status["Symbol"] == symbol]
    if not target_match.empty and target_match.iloc[0]["Target %"] > 0:
        row = target_match.iloc[0]
        trade_str = money(row["Trade $"]) if pd.notna(row["Trade $"]) else "—"
        st.caption(t(
            "🎯 Actual {actual}% → Target {target}% ({parent}% of its Sector) → Δ {delta}% → **{status}** → {action} → Trade {trade}",
            actual=f"{row['Actual %']:.1f}", target=f"{row['Target %']:.1f}", parent=f"{row['Target % of Parent']:.1f}",
            delta=f"{row['Delta %']:+.1f}", status=row["Target Status"], action=row["Rebalance Action"], trade=trade_str,
        ))

is_oversell = False
confirm_oversell = False
if symbol:
    positions = calculations.compute_current_positions(db_trades)
    match = positions[positions["Symbol"] == symbol]
    current_qty = match.iloc[0]["Quantity"] if not match.empty else 0.0
    # V4.17 -- once quantity and price are both entered, show the position now next to the
    # position if this trade is saved, so it can be weighed before Save. Nothing is written.
    market_match = all_profile.loc[all_profile["Symbol"] == symbol, "Latest Price"]
    market_price = market_match.iloc[0] if not market_match.empty else None
    preview = None
    if symbol and quantity > 0 and price > 0:
        try:
            preview = calculations.preview_trade_position(db_trades, symbol, side, quantity, price, market_price)
        except ValueError:
            preview = None  # an oversell is already explained by the warning below

    if preview is not None:
        def _position_lines(pos):
            if pos["shares"] <= 1e-9:
                return t("No shares left after this trade.")
            avg = f"\\${pos['avg_cost']:,.4f}/share" if pos["avg_cost"] is not None else "—"
            value_pl = (
                f"{'+' if pos['pl'] >= 0 else ''}{md(money(pos['pl']))} ({pos['pl_pct']:+.2f}%)"
                if pos["pl"] is not None else t("— (no cached price)")
            )
            return (
                f"**{t('Shares')}:** {pos['shares']:,.5f}  \n"
                f"**{t('Avg cost')}:** {avg}  \n"
                f"**{t('Cost basis')}:** {md(money(pos['cost_basis']))}  \n"
                f"**{t('P/L at cached price')}:** {value_pl}"
            )

        left, right = st.columns(2)
        with left:
            st.markdown(f"**{t('Current position')}**")
            st.markdown(_position_lines(preview["before"]) if preview["before"]["shares"] > 1e-9
                        else t("No current position in {symbol}.", symbol=symbol))
        with right:
            st.markdown(f"**{t('After this buy (not saved yet)') if side == 'Buy' else t('After this sell (not saved yet)')}**")
            st.markdown(_position_lines(preview["after"]))
    elif not match.empty:
        pos = match.iloc[0]
        # \$ escapes -- two bare $ in one markdown string pair up as Streamlit's inline-math
        # delimiter, mangling everything between them into a broken math-mode span.
        st.info(t(
            "Current position: **{qty} shares** of {symbol} at avg cost **{avg}/share** (cost basis {basis})",
            qty=f"{pos['Quantity']:g}", symbol=symbol, avg=f"\\${pos['Avg Cost']:,.4f}", basis=f"\\${pos['Cost Basis']:,.2f}",
        ))
    else:
        st.caption(t("No current position in {symbol}.", symbol=symbol))

    if side == "Sell" and quantity > 0 and price > 0:
        preview = calculations.estimate_sell_realized_pl(db_trades, symbol, quantity, price)
        if preview is not None:
            sign = t("gain") if preview >= 0 else t("loss")
            st.info(md(t("Estimated Realized P/L: **{amount}** ({sign}, excludes commission/fees)", amount=money(preview), sign=sign)))

        # Tolerance matches calculations.estimate_sell_realized_pl's own oversell check
        # (quantity > available + 1e-9) -- current_qty is a float64 sum accumulated across
        # every FIFO lot, so a position built from many small buys (e.g. DRIP-style trades)
        # can land a hair below its displayed, rounded value (82.0812 shown, 82.08119999...
        # actually stored). Selling exactly the displayed full position must not trip this.
        is_oversell = quantity > current_qty + 1e-9
        if is_oversell:
            st.warning(t("You only hold {qty} shares of {symbol} -- this would sell more than you have.", qty=f"{current_qty:g}", symbol=symbol))
            # Keyed by symbol+quantity (not a fixed key) so a checked confirmation never
            # silently carries over to a different oversell scenario -- each distinct
            # symbol/quantity combination needs its own fresh acknowledgement.
            confirm_oversell = st.checkbox(
                t("I understand this sells more than my current holding -- save anyway"),
                key=f"confirm_oversell_{symbol}_{quantity}",
            )

# Shared by both tabs below -- Upload Slip and Manual Entry both call
# render_trade_form, so gating the save here covers both the same way.
oversell_blocked = is_oversell and not confirm_oversell

tab_manual, tab_upload = st.tabs(["Manual Entry", "Upload Slip"])

with tab_manual:
    result = render_trade_form(
        symbol, side, quantity, price, trade_date, form_key="manual_trade", oversell_blocked=oversell_blocked,
    )
    if result:
        db.insert_trade(**result, source="manual")
        cached_db.invalidate_trades()
        if is_new_symbol and allocation_type != "Others":
            db.set_symbol_type(symbol, allocation_type)
            cached_db.invalidate_symbol_types()
        if is_new_symbol and target_pct_input > 0:
            db.set_target_allocation(symbol, target_pct_input)
            cached_db.invalidate_target_allocations()
        st.success(t("Saved: {side} {qty} {symbol} @ {price}", side=t(result["side"].capitalize()), qty=f"{result['quantity']:g}", symbol=result["symbol"], price=f"${result['price']:,.4f}"))
        _clear_outer_trade_widgets()
        st.rerun()

with tab_upload:
    uploaded = st.file_uploader(t("Slip screenshot"), type=["png", "jpg", "jpeg"], key="slip_uploader")
    if uploaded is not None:
        st.image(uploaded, width=350)
        st.button(t("Parse Slip"), on_click=_handle_parse_slip)

    if st.session_state.get("slip_parse_error"):
        st.error(st.session_state["slip_parse_error"])

    parsed_slip = st.session_state.get("parsed_slip")
    if parsed_slip:
        st.success(t("Slip parsed -- review the fields above (Trade Date/Symbol/Side/Quantity/Price), then confirm."))
        if not parsed_slip.trade_date:
            st.warning(t("Trade date wasn't visible on this slip -- defaulted to today. Please set it manually above."))
        result = render_trade_form(
            symbol, side, quantity, price, trade_date, prefill=slip_to_prefill(parsed_slip),
            form_key="slip_trade", oversell_blocked=oversell_blocked,
        )
        if result:
            db.insert_trade(**result, source="slip")
            cached_db.invalidate_trades()
            if is_new_symbol and allocation_type != "Others":
                db.set_symbol_type(symbol, allocation_type)
                cached_db.invalidate_symbol_types()
            if is_new_symbol and target_pct_input > 0:
                db.set_target_allocation(symbol, target_pct_input)
                cached_db.invalidate_target_allocations()
            del st.session_state["parsed_slip"]
            st.success(t("Saved: {side} {qty} {symbol} @ {price}", side=t(result["side"].capitalize()), qty=f"{result['quantity']:g}", symbol=result["symbol"], price=f"${result['price']:,.4f}"))
            _clear_outer_trade_widgets()
            st.rerun()
    else:
        st.caption(t("Upload a slip image and click Parse Slip to get started."))

st.divider()
st.subheader("Recent Trades")
st.caption(t("Trades logged through this page (manual or slip upload). To fix a mistake, delete the row and re-enter it."))

# Seed rows (the imported xlsx history) are deliberately not shown or deletable
# here -- this list is only for entries made through this page.
recent = db_trades[db_trades["source"].isin(["manual", "slip"])].sort_values("Trade Date", ascending=False)

# Joined on id (compute_fifo_realized_pl threads the originating trade's id
# through) so each row shows the Realized P/L it actually produced -- blank
# for buys, matching the same "reason" shown in the Dashboard's Since Last
# Statement panel.
if not recent.empty:
    realized = calculations.compute_fifo_realized_pl(db_trades).dropna(subset=["id"])[["id", "Realized P/L"]]
    recent = recent.copy()
    recent["id"] = recent["id"].astype(float)
    recent = recent.merge(realized, on="id", how="left")

if recent.empty:
    st.caption(t("No manual or slip-uploaded trades logged yet."))
else:
    header_cols = st.columns([1.2, 0.9, 0.7, 1, 1, 1.4, 1.4, 1.1])
    for col, label in zip(header_cols, ["Date", "Symbol", "Side", "Quantity", "Price", "Amount", "Realized P/L", ""]):
        col.markdown(f"**{label}**")
    for _, row in recent.iterrows():
        c1, c2, c3, c4, c5, c6, c7, c8 = st.columns([1.2, 0.9, 0.7, 1, 1, 1.4, 1.4, 1.1])
        c1.write(row["Trade Date"].strftime("%Y-%m-%d"))
        c2.write(row["Symbol"])
        c3.write(t(row["Side"]))
        c4.write(f"{row['Quantity']:g}")
        c5.write(f"${row['Price']:,.4f}" if pd.notna(row["Price"]) else "—")
        c6.write(md(money(row["Amount"])) if pd.notna(row["Amount"]) else "—")
        c7.write(md(money(row["Realized P/L"])) if pd.notna(row["Realized P/L"]) else "—")
        with c8.popover(t("Delete")):
            st.write(t(
                "Delete this {side} of {qty} {symbol} on {date}?",
                side=t(row["Side"]), qty=f"{row['Quantity']:g}", symbol=row["Symbol"],
                date=row["Trade Date"].strftime("%Y-%m-%d"),
            ))
            if st.button(t("Yes, delete"), key=f"confirm_delete_{row['id']}"):
                db.delete_trade(row["id"])
                cached_db.invalidate_trades()
                st.rerun()

if not recent.empty and recent["Realized P/L"].notna().any():
    st.caption(t("Realized P/L reflects FIFO matching against your oldest open lot for that symbol."))
