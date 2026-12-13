"""V5.1 -- Tax Year workspace: one calendar tax year at a time, six tabs
(mockup "TaxYear.dc.html"). All numbers come from core/tax_year.py."""

import pandas as pd

import cached_db
from app_pages.components.i18n_ui import tst as st, tt, year as year_text
from app_pages.components.tax_ui import DISCLAIMER, page_link, usd
from core import db, fx_rates
from core import tax_view as tv
from core import tax_year as ty

st.title("Tax Year — ยื่นภาษีรายปี")
st.caption("ห้องทำงานรายปี: ระบบดึงเงินที่ออกจาก Alpaca ในปีนั้นมาให้ เลือกรายการที่จะยื่น เช็กเอกสาร "
           "ประมาณภาษี แล้ว export ไปกรอก ภ.ง.ด.90")

base = cached_db.cached_tax_base()
mo_data = cached_db.cached_money_out()
rates = cached_db.cached_fx_rates()
state = cached_db.cached_tax_year_state()
lots, allocations, money_out = base["lots"], mo_data["allocations"], mo_data["money_out"]

items_all = ty.all_items(lots, allocations, money_out, rates, state["exclusions"])
offsets = ty.refund_offsets(lots, items_all)
years_df = state["years"].set_index("tax_year") if not state["years"].empty else pd.DataFrame()


def year_info(y):
    filed = years_df.loc[y, "filed_date"] if y in years_df.index else None
    filed = filed if isinstance(filed, str) and filed else None
    rate = years_df.loc[y, "top_rate"] if y in years_df.index else None
    rate = float(rate) if rate is not None and pd.notna(rate) else 0.20
    its = ty.year_items(items_all, y)
    return its, filed, rate, ty.year_status(its, filed)


this_year = pd.Timestamp.today().year
last_year = max([this_year] + [int(y) for y in items_all["year"].unique()])
years = list(range(2024, last_year + 1))
labels = {y: (f"{year_text(y)} ({y})" if year_text(y) != str(y) else str(y))
          + f" · {tt(ty.YEAR_STATUS_LABEL[year_info(y)[3]])}" for y in years}
if st.session_state.get("tax_year_pick") not in years:  # first visit: the latest year being prepared
    st.session_state["tax_year_pick"] = max(
        [y for y in years if year_info(y)[3] in ("preparing", "no_income")] or [this_year])
year = st.radio("ปีภาษี", years, horizontal=True, format_func=labels.get, key="tax_year_pick")

items, filed_date, top_rate, status = year_info(year)
locked = status == "filed"
summary = ty.year_summary(items, offsets.get(year))
est = ty.estimate(summary, top_rate)
check = ty.checklist(year, items, lots, money_out, base["links"], base["bank"], base["cash"], state["checklist"])
reviews = tv.review_items(base["unmatched"], base["resolutions"])
review_count = int(reviews["resolution"].isna().sum()) if not reviews.empty else 0
requests = state["requests"]

st.subheader(tt("ปีภาษี {be} ({ad})", be=ty.thai_year(year), ad=year))
notes = ty.alerts(year, summary, check, review_count, requests, status, filed_date)
if status == "not_yet":
    st.info(f"ปี {ty.thai_year(year)} ยังไม่มีเงินออกจาก Alpaca → ยังไม่มีเงินได้ต่างประเทศต้องยื่น "
            "(Checklist จะแสดงเมื่อมีการโอน)")
if notes:
    box = st.warning if any(n["level"] == "warn" for n in notes) else st.info
    box(tt("**แจ้งเตือน ({n})**  \n", n=len(notes)) + "  \n".join(f"• {tt(n['text'])}" for n in notes).replace("$", "\\$"))
if review_count:
    page_link("app_pages/tax_source_ledger.py", "tax-source-ledger", "ไปเคลียร์รายการรอตรวจสอบ → Source Ledger")

prog = ty.checklist_progress(check)
t1, t2, t3, t4, t5, t6 = st.tabs([
    "1 เลือกรายการ", f"2 Checklist เอกสาร ({prog['have']}/{prog['required']})", "3 ประมาณภาษี",
    "4 จำลองก่อนโอน", "5 Export & ยื่นแล้ว", f"6 เอกสารที่ขาด ({int((requests['status'] != 'received').sum()) if not requests.empty else 0})",
])

# --- 1 -------------------------------------------------------------------------
with t1:
    if items.empty:
        st.caption("ไม่มีเงินออกในปีนี้")
    else:
        outs = money_out[money_out["id"].isin(items["money_out_id"])].sort_values("out_date")
        st.markdown("เงินออกในปีนี้: " + " · ".join(
            f"**#{int(o['id'])}** {o['out_date']:%Y-%m-%d} {usd(o['amount_usd'])}" for _, o in outs.iterrows())
            + " — ระบบแยกให้ว่าส่วนไหนต้องยื่น")
        tax = items[items["taxable"]].copy()
        if tax.empty:
            st.success("ทุกก้อนที่ออกในปีนี้ไม่ต้องยื่น (เงินต้น / เกิดก่อน 2567 / คืนทุน / คืนภาษี)")
        else:
            st.markdown("**ก้อนที่ต้องยื่น** — ติ๊กออกได้ถ้ามีเหตุผล (เช่น ยืนยันกับสรรพากรแล้วว่าไม่ต้องยื่น)")
            all_ids = [int(a) for a in tax["allocation_id"]]

            def save_exclusions(excluded_ids):
                db.replace_tax_year_exclusions(year, excluded_ids)
                cached_db.invalidate_tax_year_state()
                st.rerun()

            b1, b2, _ = st.columns([1, 1, 3])
            n_in = int(tax["included"].sum())
            if b1.button("☑ รวมยื่นทั้งหมด", disabled=locked or n_in == len(tax)):
                save_exclusions([])
            if b2.button("☐ ไม่รวมทั้งหมด", disabled=locked or n_in == 0):
                save_exclusions(all_ids)
            view = pd.DataFrame({
                tt("รวมยื่น"): tax["included"].astype(bool), tt("ก้อนเงิน"): tax["lot_id"],
                "Symbol": tax["symbol"].fillna(""), tt("เงินออก"): "#" + tax["money_out_id"].astype(str),
                tt("ประเภทเงินได้"): tax["line"] + " " + tax["kind"].map(tv.KIND_LABEL).fillna(tax["kind"]).map(tt),
                "USD": tax["gross_usd"], tt("เรท BOT"): tax["fx_rate"], tt("บาท"): tax["income_thb"],
                tt("WHT (บาท)"): pd.to_numeric(tax["wht_thb"], errors="coerce").where(lambda v: v > 0),
                tt("หมายเหตุ"): tax["gross_missing"].map({True: "ยังไม่มียอด gross — ใช้ยอดสุทธิ", False: ""}),
            })
            # a fragment: each tick reruns only this table + its running total, not the whole page.
            # Data comes in as arguments: on a fragment rerun, module-level names such as `view`
            # already hold another tab's table.
            @st.fragment
            def selection_table(view, all_ids, year, locked, n_saved):
                total = st.empty()  # shown above the table, filled after reading the ticks
                edited = st.data_editor(
                    view, hide_index=True, width="stretch",
                    disabled=[c for c in view.columns if c != tt("รวมยื่น")] if not locked else True,
                    key=f"incl_{year}_{n_saved}",
                    column_config={"USD": st.column_config.NumberColumn(format="%.2f"),
                                   tt("เรท BOT"): st.column_config.NumberColumn(format="%.4f"),
                                   tt("บาท"): st.column_config.NumberColumn(format="localized"),
                                   tt("WHT (บาท)"): st.column_config.NumberColumn(format="localized")},
                )
                picked = edited[tt("รวมยื่น")].astype(bool)
                excluded = [a for a, inc in zip(all_ids, picked) if not inc]
                changed = set(excluded) != {a for a, inc in zip(all_ids, view[tt("รวมยื่น")]) if not inc}
                total.markdown(
                    f"**ที่เลือกอยู่: {int(picked.sum())} จาก {len(picked)} ก้อน · "
                    f"฿{edited.loc[picked, tt('บาท')].sum():,.2f} "
                    f"(US\\${edited.loc[picked, 'USD'].sum():,.2f})**"
                    + (" — ⚠ ยังไม่ได้บันทึก" if changed else ""))
                if st.button("บันทึกการเลือก", type="primary", disabled=locked or not changed):
                    save_exclusions(excluded)

            selection_table(view, all_ids, year, locked, len(state["exclusions"]))
            st.caption("ติ๊ก/ยกเลิกได้หลายช่อง ยอดที่เลือกอัปเดตทันที แล้วกด \"บันทึกการเลือก\" ครั้งเดียว")
        other = items[~items["taxable"]]
        if not other.empty:
            with st.expander(f"ก้อนที่ไม่ต้องยื่น ({len(other)} ก้อน · {usd(other['usd'].sum())})"):
                g = other.assign(reason=other["reason"].map(tt)).groupby("reason").agg(
                    **{tt("ก้อน"): ("lot_id", "count"), "USD": ("usd", "sum")}).reset_index()
                st.dataframe(g.rename(columns={"reason": tt("เหตุผล")}), hide_index=True, width="stretch",
                             column_config={"USD": st.column_config.NumberColumn(format="%.2f")})
                st.dataframe(other.assign(reason=other["reason"].map(tt))[["lot_id", "out_date", "lot_date", "usd", "reason"]].rename(columns={
                    "lot_id": tt("ก้อนเงิน"), "out_date": tt("วันที่เงินออก"), "lot_date": tt("วันที่เกิด"), "usd": "USD", "reason": tt("เหตุผล")}),
                    hide_index=True, width="stretch",
                    column_config={"USD": st.column_config.NumberColumn(format="%.2f"),
                                   tt("วันที่เงินออก"): st.column_config.DateColumn(format="YYYY-MM-DD"),
                                   tt("วันที่เกิด"): st.column_config.DateColumn(format="YYYY-MM-DD")})
        m1, m2, m3 = st.columns(3)
        m1.metric("เงินได้ต่างประเทศที่ต้องยื่น", f"฿{summary['total_income_thb']:,.2f}")
        m2.metric("เครดิตภาษีต่างประเทศ (DTA)", f"฿{summary['credit_thb']:,.2f}")
        m3.metric("เงินออกทั้งปี (USD)", f"{summary['out_usd']:,.2f}")
        if summary["refund_offset_thb"]:
            m2.caption(f"หักภาษีที่ US คืนมาแล้ว ฿{summary['refund_offset_thb']:,.2f}")
        if summary["excluded_usd"]:
            m1.caption(f"ติ๊กออก {usd(summary['excluded_usd'])}")

# --- 2 -------------------------------------------------------------------------
with t2:
    if check.empty:
        st.caption("○ ยังไม่เกิด — ไม่มีเงินออกในปีนี้ จึงยังไม่มีเอกสารที่ต้องใช้")
    else:
        st.markdown(f"พร้อมแล้ว **{prog['have']}** จาก {prog['required']} รายการ · "
                    "ที่อยู่ไฟล์อยู่ใต้ `Dropbox/Dime (Tax)/` — กดลิงก์เพื่อเปิดใน Dropbox")
        status_opts = {"have": tt("✓ มีแล้ว"), "missing": tt("☐ ขาด"), "optional": tt("– ไม่บังคับ")}
        back = {v: k for k, v in status_opts.items()}
        for group, title in ty.GROUPS.items():
            g = check[check["group"] == group]
            if g.empty:
                continue
            st.markdown(f"**{tt(title)}**")
            view = pd.DataFrame({
                tt("เอกสาร"): g["label"].map(tt), tt("รายละเอียด"): g["detail"].fillna("").map(tt),
                tt("สถานะ"): g["status"].map(status_opts),
                tt("ที่อยู่ไฟล์"): g["evidence_path"].fillna(""),
                tt("เปิด"): [tv.dropbox_url(p or h) if (p or h) else None for p, h in zip(g["evidence_path"], g["path_hint"])],
            })
            ed = st.data_editor(
                view, hide_index=True, width="stretch", key=f"ck_{year}_{group}_{len(state['checklist'])}",
                disabled=[tt("เอกสาร"), tt("รายละเอียด"), tt("เปิด")],
                column_config={
                    tt("สถานะ"): st.column_config.SelectboxColumn(options=list(status_opts.values()), required=True),
                    tt("ที่อยู่ไฟล์"): st.column_config.TextColumn(help="ใต้ Dropbox/Dime (Tax)/ เช่น 6-Dividend/1042-S_2025.pdf"),
                    tt("เปิด"): st.column_config.LinkColumn(display_text="Dropbox ↗"),
                },
            )
            dirty = False
            for (_, row), (_, e) in zip(g.iterrows(), ed.iterrows()):
                new_status, new_path = back[e[tt("สถานะ")]], (e[tt("ที่อยู่ไฟล์")] or "").strip() or None
                old_path = row["evidence_path"] if isinstance(row["evidence_path"], str) and row["evidence_path"] else None
                if new_status != row["status"] or new_path != old_path:
                    if new_path and new_status == "missing" and not old_path:
                        new_status = "have"  # typing a path means the file is there
                    db.set_tax_checklist_item(year, row["item_key"], new_status, new_path)
                    dirty = True
            if dirty:
                cached_db.invalidate_tax_year_state()
                st.rerun()
        st.caption("สถานะเริ่มต้นมาจากข้อมูลในระบบ (เช่น statement ที่นำเข้าแล้ว = มีแล้ว) — แก้ได้ทุกช่อง")

# --- 3 -------------------------------------------------------------------------
with t3:
    st.markdown(f"ประมาณภาษีจากเงินได้ต่างประเทศ **฿{summary['total_income_thb']:,.2f}** "
                "ตามอัตราภาษีขั้นสูงสุดที่คุณอยู่ (ขึ้นกับรายได้อื่นทั้งปี)")
    rate_pick = st.radio("อัตราภาษีขั้นสูงสุด", ty.BRACKETS, index=ty.BRACKETS.index(top_rate) if top_rate in ty.BRACKETS else 4,
                         horizontal=True, format_func=lambda r: f"{r:.0%}", key=f"rate_{year}")
    if rate_pick != top_rate:
        db.set_tax_year_rate(year, rate_pick)
        cached_db.invalidate_tax_year_state()
        st.rerun()
    c1, c2, c3 = st.columns(3)
    c1.metric("ภาษีไทยก่อนหักเครดิต", f"฿{est['gross_tax']:,.2f}")
    c2.metric("หักเครดิตภาษี US (DTA)", f"− ฿{est['credit']:,.2f}")
    c2.caption((f"จำกัดที่ภาษีไทยของปันผล ({est['rate']:.0%} × ฿{summary['dividend_gross_thb']:,.2f})"
                if est["credit_capped"] else "ใช้ WHT ได้เต็ม")
               + (f" · WHT ฿{summary['wht_thb']:,.2f} หักส่วนที่ US คืนมาแล้ว ฿{summary['refund_offset_thb']:,.2f}"
                  if summary["refund_offset_thb"] else ""))
    c3.metric("ประมาณภาษีที่ต้องจ่ายเพิ่ม", f"≈ ฿{est['net']:,.2f}")
    st.caption("เป็นการประมาณแบบใช้อัตราขั้นสูงสุดคูณเงินได้ ไม่ใช่การคำนวณภาษีทั้งปี — "
               "เครดิตภาษีหักได้ไม่เกินภาษีไทยของเงินปันผลก้อนนั้น · Option/เครดิต ยังรอยืนยันประเภทเงินได้")

# --- 4 -------------------------------------------------------------------------
with t4:
    latest_rate, latest_day = fx_rates.rate_on(rates, pd.Timestamp.today())
    if latest_rate is None and not rates.empty:
        last = rates.sort_values("rate_date").iloc[-1]
        latest_rate, latest_day = float(last["rate"]), pd.Timestamp(last["rate_date"])
    s1, s2, s3 = st.columns(3)
    sim_amt = s1.number_input("อยากโอนกลับ (USD)", min_value=0.0, value=1000.0, step=100.0, format="%.2f")
    sim_rate = s2.number_input(tt("เรท BOT"), value=float(latest_rate or 34.0), format="%.4f")
    s2.caption(f"ล่าสุด: {latest_day:%Y-%m-%d}" if latest_day is not None else "ไม่พบเรท")
    sim_top = s3.selectbox("อัตราภาษีขั้นสูงสุด", ty.BRACKETS, index=ty.BRACKETS.index(top_rate) if top_rate in ty.BRACKETS else 4,
                           format_func=lambda r: f"{r:.0%}")
    if sim_amt > 0:
        res = ty.simulate(lots, allocations, sim_amt, pd.Timestamp.today(), sim_rate, sim_top)
        rows = []
        for r in res:
            split = " · ".join(f"{tt(tv.KIND_LABEL.get(k, k))} ${v:,.2f}" for k, v in r["by_kind"].items())
            rows.append({tt("กติกาตัดยอด"): tt(r["label"]),
                         tt("ตัดจาก"): split + (f" · {tt('ขาด')} ${r['shortfall']:,.2f}" if r["shortfall"] else ""),
                         tt("ต้องยื่น (บาท)"): r["taxable_thb"], tt("ภาษีประมาณ (บาท)"): r["estimate"]["net"]})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch",
                     column_config={tt("ต้องยื่น (บาท)"): st.column_config.NumberColumn(format="localized"),
                                    tt("ภาษีประมาณ (บาท)"): st.column_config.NumberColumn(format="localized")})
        st.markdown(f"ยังเหลือเงินต้นที่มีหลักฐานให้โอนได้โดยไม่ต้องยื่นอีก **{usd(ty.proven_principal_left(lots, allocations))}** "
                    "— เงินต้นที่ยังรอหลักฐานไม่นับรวม")
    st.caption("จำลองเท่านั้น ยังไม่บันทึกอะไร — โอนจริงแล้วไปบันทึกที่หน้า Money Out")
    page_link("app_pages/tax_money_out.py", "tax-money-out", "ไปหน้า Money Out →")

# --- 5 -------------------------------------------------------------------------
with t5:
    pnd = ty.pnd90_lines(summary, est)
    pnd = pnd.assign(**{"ช่องใน ภ.ง.ด.90": pnd["ช่องใน ภ.ง.ด.90"].map(tt)}).rename(columns=tt)
    st.dataframe(pnd, hide_index=True, width="stretch",
                 column_config={tt("บาท"): st.column_config.NumberColumn(format="localized")})
    st.download_button(
        "ดาวน์โหลด Excel สรุปรายการ + รายการเอกสาร", type="primary",
        data=ty.export_workbook(year, items, summary, est, check, requests),
        file_name=f"tax_{ty.thai_year(year)}_pnd90.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        disabled=items.empty,
    )
    st.caption("ไฟล์ Excel มี 5 ชีต: สรุป · ช่อง ภ.ง.ด.90 · รายการทุกก้อน · รายการเอกสาร (พร้อมที่อยู่ไฟล์) · คำขอเอกสาร")
    st.divider()
    if locked:
        end = ty.statute_end(filed_date)
        st.success(f"ยื่นแล้ว {filed_date} — เงินออกของปีนี้ถูกล็อก (แก้/ลบไม่ได้) · "
                   f"สรรพากรตรวจย้อนหลังได้ถึง {end:%Y-%m-%d} เก็บเอกสารไว้จนถึงวันนั้น")
        if st.button("ยกเลิกสถานะยื่นแล้ว"):
            db.set_tax_year_filed(year, None)
            cached_db.invalidate_tax_year_state()
            st.rerun()
    else:
        f1, f2 = st.columns([1, 2])
        fdate = f1.date_input("วันที่ยื่นแบบ", value=pd.Timestamp.today().date(), key=f"fdate_{year}")
        f2.write("")
        if f2.button("Mark ว่ายื่นแล้ว", disabled=status == "not_yet"):
            db.set_tax_year_filed(year, pd.Timestamp(fdate).strftime("%Y-%m-%d"))
            cached_db.invalidate_tax_year_state()
            st.rerun()
        st.caption("กดหลังยื่น ภ.ง.ด.90 จริง — ระบบจะล็อกเงินออกของปีนี้ และเริ่มนับอายุความ 5 ปี")

# --- 6 -------------------------------------------------------------------------
with t6:
    st.markdown("เอกสารที่ยังขาด และการขอเอกสาร — เปลี่ยนสถานะได้ในตาราง (ยังไม่ขอ → ขอแล้ว → ได้รับแล้ว)")
    req_label = {k: tt(v) for k, v in ty.REQUEST_LABEL.items()}
    CHANNELS = ["อีเมล", "LINE", "โทร", "สาขา", "แอป"]
    ch_show = {c: tt(c) for c in CHANNELS}
    ch_back = {v: k for k, v in ch_show.items()}
    req_back = {v: k for k, v in req_label.items()}
    cols = ["id", "document", "period", "use_for", "request_from", "channel", "requested_on", "status", "evidence_path"]
    r = requests[cols].copy() if not requests.empty else pd.DataFrame(columns=cols)
    view = pd.DataFrame({
        "id": r["id"], tt("เอกสาร"): r["document"], tt("ช่วงที่ขาด"): r["period"], tt("ใช้เป็นหลักฐาน"): r["use_for"],
        tt("ขอจาก"): r["request_from"], tt("ช่องทาง"): r["channel"].map(lambda c: ch_show.get(c, c)), tt("วันที่ขอ"): r["requested_on"],
        tt("สถานะ"): r["status"].map(req_label), tt("ที่อยู่ไฟล์"): r["evidence_path"],
    })
    ed = st.data_editor(
        view, hide_index=True, width="stretch", num_rows="dynamic", key=f"req_{len(requests)}",
        disabled=["id"],
        column_config={"id": None,
                       tt("สถานะ"): st.column_config.SelectboxColumn(options=list(req_label.values()), default=req_label["not_requested"]),
                       tt("ช่องทาง"): st.column_config.SelectboxColumn(options=list(ch_show.values())),
                       tt("วันที่ขอ"): st.column_config.TextColumn(help="YYYY-MM-DD")},
    )
    if st.button("บันทึกตารางคำขอ"):
        keep = set()
        for _, e in ed.iterrows():
            if not isinstance(e[tt("เอกสาร")], str) or not e[tt("เอกสาร")].strip():
                continue
            st_val = req_back.get(e[tt("สถานะ")], "not_requested")
            when = e[tt("วันที่ขอ")] if isinstance(e[tt("วันที่ขอ")], str) and e[tt("วันที่ขอ")] else None
            if st_val != "not_requested" and not when:
                when = pd.Timestamp.today().strftime("%Y-%m-%d")
            rec = {"document": e[tt("เอกสาร")].strip(), "period": e[tt("ช่วงที่ขาด")], "use_for": e[tt("ใช้เป็นหลักฐาน")],
                   "request_from": e[tt("ขอจาก")], "channel": ch_back.get(e[tt("ช่องทาง")], e[tt("ช่องทาง")]), "requested_on": when, "status": st_val,
                   "evidence_path": e[tt("ที่อยู่ไฟล์")] or None}
            rid = int(e["id"]) if pd.notna(e["id"]) else None
            keep.add(db.save_doc_request(rec, request_id=rid))
        for rid in set(requests["id"].astype(int)) - keep if not requests.empty else []:
            db.delete_doc_request(rid)
        cached_db.invalidate_tax_year_state()
        st.rerun()
    st.caption("ได้รับแล้ว → เก็บไฟล์ใน Dropbox แล้วใส่ที่อยู่ไฟล์ในแท็บ 2 Checklist")

    sugg = ty.suggested_requests(base["unmatched"], base["resolutions"])
    if not sugg.empty:
        have = set(zip(requests["document"], requests["period"])) if not requests.empty else set()
        sugg = sugg[[(d, p) not in have for d, p in zip(sugg["document"], sugg["period"])]]
    if not sugg.empty:
        st.markdown("**ระบบเดาว่าน่าจะขาด** (จากรายการเงินเข้า/ออกที่ยังจับคู่ไม่ได้)")
        st.dataframe(sugg.assign(document=sugg["document"].map(tt), period=sugg["period"].map(tt),
                                 use_for=sugg["use_for"].map(tt), request_from=sugg["request_from"].map(tt)).rename(
                         columns={"document": tt("เอกสาร"), "period": tt("ช่วงที่ขาด"), "use_for": tt("ใช้เป็นหลักฐาน"),
                                  "request_from": tt("ขอจาก"), "items": tt("รายการที่ติด")}),
                     hide_index=True, width="stretch")
        if st.button("เพิ่มทั้งหมดเป็นคำขอ (สถานะ: ยังไม่ขอ)"):
            for _, s in sugg.iterrows():
                db.save_doc_request({"document": s["document"], "period": s["period"], "use_for": s["use_for"],
                                     "request_from": s["request_from"], "status": "not_requested"})
            cached_db.invalidate_tax_year_state()
            st.rerun()

st.caption(DISCLAIMER)
