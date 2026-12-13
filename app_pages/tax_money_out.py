import pandas as pd

import cached_db
from app_pages.components.i18n_ui import tst as st, tt
from app_pages.components.tax_ui import DISCLAIMER, copy_link, usd
from core import db, fx_rates
from core import money_out as mo
from core import tax_view as tv

# Tax years already filed (ภ.ง.ด.90 submitted, marked on the Tax Year page) are read-only.
FILED_YEARS: set = cached_db.filed_years()

st.title("Money Out — บันทึกเงินออก")
st.caption(
    "บันทึกทุกครั้งที่โอนเงินกลับธนาคารไทยหรือรูดบัตร Dime! Nern แล้วเลือกว่าตัดจากก้อนเงินไหน "
    "ก้อนที่ตัดแล้วจะถูกหักยอดคงเหลือ จึงไม่ถูกนับซ้ำ"
)

base = cached_db.cached_tax_base()
mo_data = cached_db.cached_money_out()
rates = cached_db.cached_fx_rates()
lots = base["lots"]
allocations = mo_data["allocations"]
table = tv.ledger_table(lots, allocations)

kind = st.radio("ประเภท", ["remit", "nern_card"], horizontal=True,
                format_func={"remit": tt("โอนกลับธนาคารไทย"), "nern_card": tt("รูดบัตร Dime! Nern")}.get)
if kind == "nern_card":
    st.info("รูดบัตร Nern = ใช้เงินในต่างประเทศ ไม่ได้นำเงินเข้าไทย → ยังไม่เปิดสวิตช์ภาษี "
            "แต่ระบบจะบันทึกว่าก้อนไหนถูกใช้ไป เพื่อไม่ให้นับซ้ำและย้อนดูได้ภายหลัง")

c1, c2, c3, c4 = st.columns(4)
out_date = c1.date_input("วันที่", value=pd.Timestamp.today().date())
amount = c2.number_input("ยอดเงิน (USD)", min_value=0.0, step=10.0, format="%.2f")
auto_rate, rate_day = fx_rates.rate_on(rates, out_date)
rate = c3.number_input("เรท BOT (฿/$)", value=float(auto_rate or 0.0), format="%.4f", key=f"rate_{out_date}")
c3.caption(f"ดึงอัตโนมัติ: {rate_day.date() if rate_day is not None else 'ไม่พบเรท'} · แก้ได้ "
           "(ข้อมูล ธปท. ผ่าน Frankfurter — ชั่วคราว)")
c4.metric("เทียบเป็นเงินบาท", f"฿{amount * rate:,.2f}" if rate else "—")

ev_default = tv.evidence_path_for(kind, out_date)
evidence_path = st.text_input("ที่อยู่ไฟล์หลักฐานใน Dropbox (ใต้ Dropbox/Dime (Tax)/)", value=ev_default,
                              key=f"ev_{kind}_{out_date}")
copy_link(evidence_path, "ลิงก์ Dropbox (คัดลอกไปเปิดใน Browser ได้เลย — ถ้ายังไม่ได้วางไฟล์ Dropbox จะแจ้งว่าไม่พบ)")

destination, cash_movement_id = None, None
if kind == "remit":
    d1, d2 = st.columns(2)
    destination = d1.selectbox("เงินเข้าบัญชีไหน", ["fcd", "save", "other"],
                               format_func={"fcd": "FCD ••3493", "save": "Save ••3094", "other": tt("อื่นๆ")}.get)
    cash = base["cash"]
    near = cash[(cash["kind"] == "withdrawal")
                & ((cash["trade_date"] - pd.Timestamp(out_date)).dt.days.abs() <= 5)]
    options = [None] + near["id"].astype(int).tolist()
    by_id = near.set_index("id")
    cash_movement_id = d2.selectbox(
        "ผูกกับรายการถอนจาก Alpaca (STKSWO)", options,
        format_func=lambda i: tt("— ไม่ผูก —") if i is None else
        f"{by_id.loc[i, 'trade_date']:%Y-%m-%d} · ${-by_id.loc[i, 'amount_usd']:,.2f} · {by_id.loc[i, 'ref_code']}",
    )
note = st.text_input("ร้านค้า / หมายเหตุ" if kind == "nern_card" else "บัญชีปลายทางในไทย (ไม่บังคับ) / หมายเหตุ")

COL_LOT, COL_AMT = tt("ก้อนเงิน"), tt("ตัดยอด (USD)")
st.subheader("ตัดยอดจากก้อนเงินไหน")
rule = st.radio("กติกาการตัดยอด", ["principal", "profit", "manual"], horizontal=True,
                format_func={"principal": tt("เงินต้นก่อน (ระบบแนะนำ)"), "profit": tt("กำไรเก่าสุดก่อน"),
                             "manual": tt("เลือกเอง")}.get)

available = table[table["allocatable"] & (table["date"] <= pd.Timestamp(out_date)) & (table["remaining_usd"] > 0.005)]
labels = {r["lot_id"]: f"{r['lot_id']} | {tt(r['kind_label'])} {r['symbol'] if isinstance(r['symbol'], str) else ''} · {r['date']:%Y-%m-%d} · "
                       f"{tt(r['status_label'])} · {tt('คงเหลือ')} ${r['remaining_usd']:,.2f}"
          for _, r in available.iterrows()}

suggestion = None
if rule != "manual" and amount > 0:
    suggestion = mo.suggest_allocation(lots, allocations, amount, out_date, rule)
    seed = pd.DataFrame([{COL_LOT: labels.get(a["lot_id"], a["lot_id"]), COL_AMT: a["amount_usd"]}
                         for a in suggestion["allocations"]], columns=[COL_LOT, COL_AMT])
    if suggestion["shortfall"] > 0:
        st.warning(f"ก้อนที่ระบบเสนอได้ไม่พอ ขาดอีก {usd(suggestion['shortfall'])} — "
                   "เพิ่มก้อนเอง (เช่น เงินต้นที่ยังรอหลักฐาน) หรือแก้ยอด")
else:
    seed = pd.DataFrame([{COL_LOT: None, COL_AMT: 0.0}])

editor_key = f"alloc_{kind}_{out_date}_{amount:.2f}_{rule}_{len(mo_data['money_out'])}"
edited = st.data_editor(
    seed, num_rows="dynamic", width="stretch", key=editor_key,
    column_config={
        COL_LOT: st.column_config.SelectboxColumn(COL_LOT, options=list(labels.values()), width="large"),
        COL_AMT: st.column_config.NumberColumn(COL_AMT, min_value=0.0, format="%.2f"),
    },
)
picks = [{"lot_id": str(r[COL_LOT]).split(" | ")[0], "amount_usd": round(float(r[COL_AMT] or 0), 2)}
         for _, r in edited.iterrows() if r[COL_LOT] and (r[COL_AMT] or 0) > 0]

edited_vs_suggestion = suggestion is not None and picks != suggestion["allocations"]
reason = ""
if rule == "manual" or edited_vs_suggestion:
    reason = st.text_area("เหตุผลที่เลือกเอง (บันทึกไว้เป็นหลักฐาน)")

errors = mo.validate_allocation(lots, allocations, picks, amount, out_date) if amount > 0 else ["ใส่ยอดเงิน"]
by_status = {}
status_of = table.set_index("lot_id")["status"]
for p in picks:
    s = status_of.get(p["lot_id"], "?")
    by_status[s] = by_status.get(s, 0.0) + p["amount_usd"]
total = sum(p["amount_usd"] for p in picks)
taxable_usd = by_status.get("taxable", 0.0)

s1, s2, s3, s4 = st.columns(4)
s1.metric("ยอดตัดรวม / ยอดเงินออก (USD)", f"{total:,.2f} / {amount:,.2f}")
s2.metric("เงินต้น", f"${by_status.get('principal', 0.0):,.2f}")
s3.metric("ไม่ต้องยื่น", f"${by_status.get('exempt', 0.0):,.2f}")
if kind == "nern_card":
    s4.metric("กำไร/ปันผลที่ใช้ (ยังไม่ต้องยื่น)", f"${taxable_usd:,.2f}")
    s4.caption("ใช้ในต่างประเทศ — ยังไม่เปิดสวิตช์ภาษี")
else:
    s4.metric("ต้องยื่น (กำไร/ปันผล ตั้งแต่ 2567)", f"${taxable_usd:,.2f}")
    s4.caption(f"≈ ฿{taxable_usd * rate:,.2f} ต้องรวมยื่น ภ.ง.ด.90" if rate and taxable_usd else "฿0.00 — ไม่มีเงินได้ต้องยื่น")
if by_status.get("review"):
    st.warning(f"มีเงินต้นที่ยังไม่มีหลักฐาน {usd(by_status['review'])} — สรรพากรอาจถือเป็นเงินได้ "
               "ถ้าพิสูจน์ไม่ได้ ควรหาหลักฐานก่อนยื่น")

if errors and amount > 0:
    st.error(tt("บันทึกไม่ได้: ") + " · ".join(tt(e) for e in errors).replace("$", "\\$"))
locked = pd.Timestamp(out_date).year in FILED_YEARS
if locked:
    st.error(f"ปีภาษี {pd.Timestamp(out_date).year} ยื่นแล้ว — บันทึกเพิ่มไม่ได้")

b1, b2 = st.columns([1, 5])
if b1.button("บันทึกเงินออก", type="primary", disabled=bool(errors) or locked):
    record = {
        "out_date": pd.Timestamp(out_date).strftime("%Y-%m-%d"), "kind": kind, "amount_usd": float(amount),
        "fx_rate": float(rate) if rate else None, "fx_source": fx_rates.SOURCE_FRANKFURTER_BOT,
        "destination": destination, "cash_movement_id": cash_movement_id, "rule": rule,
        "evidence_path": evidence_path or None,
        "note": " | ".join(x for x in [note, reason and f"เหตุผล: {reason}"] if x) or None,
    }
    mid = db.save_money_out(record, picks, filed_years=FILED_YEARS)
    cached_db.invalidate_money_out()
    st.success(f"บันทึกแล้ว (#{mid}) — ตัดยอด {len(picks)} ก้อน")
    st.rerun()
if b2.button("ล้างฟอร์ม"):
    for k in [k for k in st.session_state if str(k).startswith(("alloc_", "rate_", "ev_"))]:
        del st.session_state[k]
    st.rerun()

st.divider()
st.subheader("ประวัติเงินออก")
hist = tv.money_out_table(mo_data["money_out"], allocations, table)
if hist.empty:
    st.caption("ยังไม่มีการบันทึกเงินออก")
else:
    widths = [0.5, 1, 1, 1, 0.8, 1.2, 3, 0.8]
    for col, label in zip(st.columns(widths), ["ID", "วันที่", "ประเภท", "USD", "เรท", "บาท", "ตัดจาก", ""]):
        col.markdown(f"**{tt(label)}**")
    for _, r in hist.iterrows():
        cols = st.columns(widths)
        cols[0].write(f"#{r['id']}")
        cols[1].write(f"{r['out_date']:%Y-%m-%d}")
        cols[2].write(tt(r["kind_label"]))
        cols[3].write(usd(r["amount_usd"]))
        cols[4].write(f"{r['fx_rate']:.2f}" if r["fx_rate"] else "—")
        cols[5].write(f"฿{r['amount_thb']:,.2f}" if r["amount_thb"] is not None else "—")
        cols[6].markdown(f"{tt(r['split']).replace('$', chr(92) + '$')}  \n<small>{r['detail'].replace('$', '&#36;')}</small>"
                         + (f"  \n<small>📁 [{r['evidence_path']}]({tv.dropbox_url(r['evidence_path'])})</small>"
                            if r["evidence_path"] else ""),
                         unsafe_allow_html=True)
        if r["out_date"].year in FILED_YEARS:
            cols[7].caption("ล็อก (ยื่นแล้ว)")
        else:
            with cols[7].popover("ลบ"):
                st.write(f"ลบเงินออก #{r['id']} ยอด {usd(r['amount_usd'])}? ยอดจะคืนให้ก้อนเงินที่ตัดไป")
                if st.button("ยืนยันลบ", key=f"del_mo_{r['id']}"):
                    db.delete_money_out(r["id"], filed_years=FILED_YEARS)
                    cached_db.invalidate_money_out()
                    st.rerun()

st.caption(DISCLAIMER)
