import pandas as pd

import cached_db
from app_pages.components.i18n_ui import tst as st, tt, year as year_text
from app_pages.components.tax_ui import DISCLAIMER, badge, copy_link, usd
from core import db
from core import tax_view as tv

SIDE_LABEL = {
    "alpaca_deposit": "เงินเข้า Alpaca (STKSWI)", "alpaca_withdrawal": "ถอนออกจาก Alpaca (STKSWO)",
    "save_out": "เงินออกจาก Save ••3094", "fcd_in": "เงินเข้า FCD ••3493", "fcd_out": "เงินออกจาก FCD ••3493",
}
RESOLUTION_LABEL = {"principal": "เป็นเงินต้น (แนบหลักฐาน)", "not_stock": "ไม่เกี่ยวกับหุ้น",
                    "awaiting_docs": "รอเอกสารเพิ่ม"}

st.title("Source Ledger — ก้อนเงิน")
st.caption(
    "เงินทุกก้อนในบัญชี สร้างจาก transaction เดิมโดยอัตโนมัติ (เงินฝาก, การขายแบบ FIFO, ปันผล, option, ดอกเบี้ย) "
    "เลือกแถวเพื่อย้อนรอยว่าก้อนนี้มาจากไหน และถูกใช้ไปกับเงินออกครั้งไหน"
)

base = cached_db.cached_tax_base()
mo_data = cached_db.cached_money_out()
table = tv.ledger_table(base["lots"], mo_data["allocations"])
reviews = tv.review_items(base["unmatched"], base["resolutions"])
pending = reviews[reviews["resolution"].isna() | (reviews["resolution"] == "awaiting_docs")]

MONEY_COLS = [tt(c) for c in ('ยอดตั้งต้น', 'ใช้แล้ว', 'คงเหลือ')]


def cols(mapping):
    return {k: tt(v) for k, v in mapping.items()}


tab_lots, tab_review = st.tabs(["ก้อนเงิน", f"รอตรวจสอบ ({len(pending)})"])

with tab_lots:
    ports = [p for p in ["Growth", "Dividend", "Option", "Others", "Cash"] if p in set(table["port"])]
    port_opts = ["all", "Principal"] + ports + ["Review"]
    port_names = {"all": "ทั้งหมด", "Principal": "เงินต้น", "Cash": "ดอกเบี้ย (Cash)",
                  "Review": f"เงินต้นรอหลักฐาน ({int((table['status'] == 'review').sum())})"}
    port = st.radio("กรอง", port_opts, horizontal=True, format_func=lambda k: tt(port_names.get(k, k)))
    f1, f2, f3 = st.columns([1, 1, 1])
    years = sorted(table["tax_year"].unique().tolist(), reverse=True)
    year = f1.selectbox("ปีที่เกิด", [None] + years, format_func=lambda y: tt("ทุกปี") if y is None else (
        f"{year_text(y)} ({y})" if year_text(y) != str(y) else str(y)))
    statuses = f2.multiselect("สถานะภาษี", list(tv.STATUS_LABEL), format_func=lambda k: tt(tv.STATUS_LABEL[k]))
    grouped = f3.toggle("รวมกลุ่มตามเดือน", value=True,
                        help="เงินต้นจริงเป็นการโอนเล็กๆ หลายครั้ง — รวมเป็นแถวต่อเดือนเพื่อให้อ่านง่าย")

    view = tv.filter_ledger(table, port, year)
    if statuses:
        view = view[view["status"].isin(statuses)]

    usable = view[view["allocatable"]]
    t1, t2, t3, t4 = st.columns(4)
    t1.metric("จำนวนก้อน", f"{len(view):,}")
    t2.metric("ยอดตั้งต้นรวม (ไม่รวมขาดทุน)", f"${usable['amount_usd'].sum():,.2f}")
    t3.metric("คงเหลือรวม", f"${usable['remaining_usd'].sum():,.2f}")
    t4.metric("ขาดทุนรวม (ไม่หักลบ)", f"${view.loc[~view['allocatable'], 'amount_usd'].sum():,.2f}")

    if grouped:
        g = tv.group_by_month(view)
        g = g.assign(kind_label=g["kind_label"].map(tt), status_label=g["status_label"].map(tt))
        st.dataframe(
            g.rename(columns=cols({"month": "เดือน", "kind_label": "ประเภท", "status_label": "สถานะภาษี", "lots": "ก้อน",
                                   "amount_usd": "ยอดตั้งต้น", "used_usd": "ใช้แล้ว", "remaining_usd": "คงเหลือ"})),
            hide_index=True, width="stretch",
            column_config={c: st.column_config.NumberColumn(format="$%.2f") for c in MONEY_COLS},
        )
        st.caption("ปิด \"รวมกลุ่มตามเดือน\" เพื่อเลือกดูรายก้อนและย้อนรอย")
    else:
        show = view.sort_values(["date", "lot_id"], ascending=False).reset_index(drop=True)
        event = st.dataframe(
            show.assign(date=show["date"].dt.strftime("%Y-%m-%d"), symbol=show["symbol"].fillna(""),
                        origin=show["origin"].fillna("").map(tt), kind_label=show["kind_label"].map(tt),
                        status_label=show["status_label"].map(tt))[
                ["lot_id", "date", "kind_label", "port", "symbol", "origin", "status_label", "amount_usd",
                 "used_usd", "remaining_usd"]].rename(columns=cols({
                    "lot_id": "ก้อนเงิน", "date": "วันที่เกิด", "kind_label": "ประเภท", "port": "Port",
                    "symbol": "Symbol", "origin": "ที่มา (transaction)", "status_label": "สถานะภาษี",
                    "amount_usd": "ยอดตั้งต้น", "used_usd": "ใช้แล้ว", "remaining_usd": "คงเหลือ"})),
            hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row",
            column_config={c: st.column_config.NumberColumn(format="$%.2f") for c in MONEY_COLS},
            key="ledger_table",
        )
        st.caption("การขายที่ขาดทุนไม่สร้างก้อนกำไร และไม่นำไปหักลบกับรายการอื่น ตามหลักคิดภาษีรายรายการ")
        rows = event.selection.rows if event and event.selection else []
        if rows:
            lot = show.iloc[rows[0]]
            st.subheader(f"ย้อนรอยก้อนเงิน {lot['lot_id']}")
            st.markdown(
                f"{badge(lot['status'], tt(lot['status_label']))} &nbsp; {tt(lot['kind_label'])} "
                f"{lot['symbol'] if isinstance(lot['symbol'], str) else ''} · เกิด {lot['date']:%Y-%m-%d} · Port {lot['port']}",
                unsafe_allow_html=True)
            st.markdown(f"ยอดตั้งต้น {usd(lot['amount_usd'])} · ใช้แล้ว {usd(lot['used_usd'])} · "
                        f"คงเหลือ {usd(lot['remaining_usd'])}")
            if lot["kind"] == "dividend" and pd.notna(lot["gross_usd"]):
                st.caption(f"ปันผล gross {usd(lot['gross_usd'])} − WHT {usd(lot['wht_usd'] or 0)}")
            if lot["origin"]:
                st.caption(tt("ที่มา: ") + tt(str(lot["origin"])).replace("$", "\\$"))

            if lot["kind"] == "principal":
                dep_id = int(lot["lot_id"].split("-")[1])
                route = tv.principal_route(dep_id, base["links"], base["bank"], base["cash"])
                if route:
                    st.markdown("**เส้นทางเงินต้น**")
                    st.markdown("  →  ".join(
                        f"**{s['step']}** {s['amount'].replace('$', chr(92) + '$')} ({s['date']:%Y-%m-%d}, {tt(s['note'])})"
                        for s in route))
                    for s in route:
                        copy_link(s.get("evidence"), f"หลักฐาน {s['step']} ({s['date']:%Y-%m-%d})")
                else:
                    st.warning("ยังจับคู่ไม่ได้ — ไม่พบรายการธนาคารที่ตรงกัน (มักเพราะยังไม่มี statement เดือนนั้น) "
                               "ระบุเองได้ที่แท็บ \"รอตรวจสอบ\"")

            trace = tv.lot_trace(lot["lot_id"], mo_data["allocations"], mo_data["money_out"])
            st.markdown("**ถูกใช้ไปกับเงินออก**")
            if trace.empty:
                st.caption("ยังไม่ถูกใช้ — ยังอยู่ในบัญชีต่างประเทศทั้งก้อน")
            else:
                st.dataframe(trace.assign(out_date=trace["out_date"].dt.strftime("%Y-%m-%d"),
                                          kind_label=trace["kind_label"].map(tt)).rename(columns=cols({
                    "money_out_id": "เงินออก #", "out_date": "วันที่", "kind_label": "ประเภท", "amount_usd": "ตัดไป"})),
                    hide_index=True, column_config={tt("ตัดไป"): st.column_config.NumberColumn(format="$%.2f")})
                mo_ev = mo_data["money_out"].set_index("id")["evidence_path"]
                for mid in trace["money_out_id"]:
                    copy_link(mo_ev.get(mid), f"หลักฐานเงินออก #{int(mid)}")

with tab_review:
    st.caption("เงินเข้า/ออกที่ระบบจับคู่ไม่ได้ ระบบไม่เดา — ตรวจแล้วระบุเอง ส่วนใหญ่เกิดจาก statement ธนาคารเดือนนั้นยังไม่มี")
    show_all = st.toggle("แสดงรายการที่ตัดสินแล้วด้วย", value=False)
    rv = (reviews if show_all else pending).sort_values(["date", "side"]).reset_index(drop=True)
    if rv.empty:
        st.success("ไม่มีรายการรอตรวจสอบ")
    else:
        rv_show = rv.assign(
            date=rv["date"].dt.strftime("%Y-%m-%d"), side_label=rv["side"].map(SIDE_LABEL).map(tt),
            amount_txt=[f"฿{a:,.2f}" if c == "THB" else f"${a:,.2f}" for a, c in zip(rv["amount"], rv["currency"])],
            resolution_label=rv["resolution"].map(RESOLUTION_LABEL).fillna("ยังไม่ระบุ").map(tt))
        ev = st.dataframe(
            rv_show[["date", "side_label", "amount_txt", "resolution_label", "note"]].rename(columns={
                "date": tt("วันที่"), "side_label": tt("รายการ"), "amount_txt": tt("ยอด"),
                "resolution_label": tt("ผลตรวจ"), "note": tt("หมายเหตุ")}),
            hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row", key="review_table")
        sel = ev.selection.rows if ev and ev.selection else []
        if sel:
            item = rv.iloc[sel[0]]
            st.markdown(f"**{tt(SIDE_LABEL.get(item['side'], item['side']))}** · {item['date']:%Y-%m-%d} · "
                        f"{rv_show.iloc[sel[0]]['amount_txt'].replace('$', chr(92) + '$')}")
            if item["side"] in ("save_out", "fcd_in", "fcd_out"):
                bank_ev = base["bank"].set_index("id")["evidence_path"].get(int(item["id"]))
                copy_link(bank_ev, "statement ธนาคารที่มีรายการนี้")
            if isinstance(item["evidence_path"], str) and item["evidence_path"]:
                copy_link(item["evidence_path"], "หลักฐานที่ระบุไว้")
            with st.form(f"resolve_{item['side']}_{item['id']}"):
                current = item["resolution"] if isinstance(item["resolution"], str) else "awaiting_docs"
                res = st.radio("ระบุเองเมื่อตรวจแล้ว", list(RESOLUTION_LABEL), horizontal=True,
                               index=list(RESOLUTION_LABEL).index(current), format_func=lambda k: tt(RESOLUTION_LABEL[k]))
                note = st.text_input("หมายเหตุ", value=item["note"] if isinstance(item["note"], str) else "")
                ev_path = st.text_input("ที่อยู่ไฟล์หลักฐานใน Dropbox",
                                        value=item["evidence_path"] if isinstance(item["evidence_path"], str) else "")
                ok = st.form_submit_button("บันทึกผลตรวจ", type="primary")
            if ok:
                db.set_review_resolution(item["side"], int(item["id"]), res, note or None, ev_path or None)
                cached_db.invalidate_tax_base()
                st.rerun()
            if isinstance(item["resolution"], str) and st.button("ล้างผลตรวจ (กลับเป็นยังไม่ระบุ)"):
                db.clear_review_resolution(item["side"], int(item["id"]))
                cached_db.invalidate_tax_base()
                st.rerun()

st.caption(DISCLAIMER)
