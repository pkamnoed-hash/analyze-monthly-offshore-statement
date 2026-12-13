import pandas as pd

import cached_db
from app_pages.components.i18n_ui import tst as st, tt, tt_df, year as year_text
from app_pages.components.tax_ui import DISCLAIMER, page_link, status_bar, usd
from core import tax_view as tv

st.title("Tax Dashboard")
st.caption(
    "ภาพรวมเงินทุกก้อนในบัญชีต่างประเทศ: เงินต้น · กำไร/ปันผลที่ยังไม่โอนกลับ · โอนกลับไทยแล้ว · "
    "ใช้ผ่านบัตร Dime! Nern — ตัวเลขเป็น USD"
)

base = cached_db.cached_tax_base()
mo_data = cached_db.cached_money_out()
table = tv.ledger_table(base["lots"], mo_data["allocations"])
reviews = tv.review_items(base["unmatched"], base["resolutions"])

years = sorted(table["tax_year"].unique().tolist(), reverse=True)
ports = [p for p in ["Dividend", "Growth", "Option", "Others", "Cash"] if p in set(table["port"])]
f1, f2 = st.columns(2)
year = f1.radio("ปีภาษี", [None] + years, horizontal=True,
                format_func=lambda y: tt("ทั้งหมด") if y is None else (
                    f"{year_text(y)} ({y})" if year_text(y) != str(y) else str(y)))
port = f2.radio("Port", ["all"] + ports, horizontal=True, format_func=lambda p: tt("ทุก Port") if p == "all" else p)

m = tv.dashboard_metrics(table, mo_data["allocations"], mo_data["money_out"], reviews, year=year, port=port)
split = m["remitted_split"]

c1, c2, c3 = st.columns(3)
c1.metric("เงินต้นคงเหลือ (มีหลักฐาน)", f"${m['principal_remaining']:,.2f}")
c1.caption(f"โอนกลับได้โดยไม่เสียภาษี · ยังไม่มีหลักฐานอีก {usd(m['unproven_principal'])} (รอตรวจสอบ)")
c2.metric("กำไร/ปันผล ยังไม่โอนกลับ", f"${m['taxable_remaining']:,.2f}")
c2.caption("เกิดตั้งแต่ 2567 → ต้องยื่นเมื่อโอนเข้าไทย")
c3.metric("ได้รับยกเว้น (เกิดก่อน 2567)", f"${m['exempt_remaining']:,.2f}")
c3.caption("กำไร/ปันผลก่อนปี 2567 ที่ยังเหลือ")

c4, c5, c6 = st.columns(3)
c4.metric("โอนกลับไทยแล้ว", f"${m['remitted_total']:,.2f}")
c4.caption(f"ต้น {usd(split.get('principal', 0))} · ยกเว้น {usd(split.get('exempt', 0))} · "
           f"ต้องยื่น {usd(split.get('taxable', 0))}"
           + (f" · ยังไม่มีหลักฐาน {usd(split['review'])}" if split.get("review") else ""))
c5.metric("ใช้ผ่านบัตร Dime! Nern", f"${m['nern_total']:,.2f}")
c5.caption("ใช้ในต่างประเทศ — ยังไม่เปิดสวิตช์ภาษี")
c6.metric("ภาษีถูกหัก ณ ที่จ่าย US (WHT)", f"${m['wht_total']:,.2f}")
c6.caption(f"ส่วนของปันผลที่โอนกลับแล้ว (ใช้เป็นเครดิตภาษี DTA ได้) {usd(m['wht_used'])}")

if m["review_count"]:
    st.warning(f"รอตรวจสอบ {m['review_count']} รายการ — เงินเข้า/ออกที่ยังจับคู่ไม่ได้ ยังไม่นับเป็นเงินต้น")
    page_link("app_pages/tax_source_ledger.py", "tax-source-ledger", "ดูรายการรอตรวจสอบ →")

st.subheader("เงินคงเหลือในต่างประเทศ แยกตามสถานะภาษี")
status_bar([
    ("principal", "เงินต้น", m["principal_remaining"]),
    ("review", "เงินต้นรอหลักฐาน", m["unproven_principal"]),
    ("taxable", "ต้องยื่นเมื่อโอน", m["taxable_remaining"]),
    ("exempt", "ยกเว้น", m["exempt_remaining"]),
])
st.caption(f"ขาดทุนรวม {usd(m['losses'])} ไม่นำมาหักลบกับกำไร (คิดภาษีรายรายการ) — "
           "เงินจริงในบัญชีจึงน้อยกว่าผลรวมของก้อนเงิน")

left, right = st.columns([1.1, 1])
with left:
    st.subheader("กำไร/ปันผล แยกตาม Port")
    pt = tv.port_table(table, year=year)
    pt = pt.assign(port=pt["port"].map(tt)).rename(columns={
        "port": "Port", "arisen_usd": tt("เกิดขึ้นทั้งหมด"), "used_usd": tt("ใช้/โอนแล้ว"), "remaining_usd": tt("คงเหลือ")})
    st.dataframe(
        pt, hide_index=True, width="stretch",
        column_config={c: st.column_config.NumberColumn(format="$%.2f")
                       for c in [tt("เกิดขึ้นทั้งหมด"), tt("ใช้/โอนแล้ว"), tt("คงเหลือ")]},
    )
with right:
    st.subheader("เงินออกล่าสุด")
    out = tv.money_out_table(mo_data["money_out"], mo_data["allocations"], table).head(5)
    if out.empty:
        st.caption("ยังไม่มีการบันทึกเงินออก")
    else:
        st.dataframe(
            out.assign(out_date=out["out_date"].dt.strftime("%Y-%m-%d"), kind_label=out["kind_label"].map(tt),
                       split=out["split"].map(tt))[["out_date", "kind_label", "amount_usd", "split"]]
            .rename(columns={"out_date": tt("วันที่"), "kind_label": tt("ประเภท"), "amount_usd": "USD",
                             "split": tt("ตัดจาก")}),
            hide_index=True, width="stretch",
            column_config={"USD": st.column_config.NumberColumn(format="$%.2f")},
        )
    page_link("app_pages/tax_money_out.py", "tax-money-out", "ดูทั้งหมด / บันทึกเงินออก →")

st.caption("ไม่นับรายการหุ้นไทยและกองทุนรวมใน Dime เพราะไม่ใช่เงินได้จากต่างประเทศ")
st.caption(DISCLAIMER)
