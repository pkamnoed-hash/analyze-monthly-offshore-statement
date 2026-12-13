"""V5.3 -- Thai text, keyed by the exact English text used in the code (see core/i18n.py).

Keep the {placeholders} of the English key in every translation (tests/test_i18n.py checks
it). Finance words the user says in English (Dividend, Rebalance, P/L, Setup ...) stay in
English inside Thai sentences.
"""

TH_TEXT: dict[str, str] = {
    # --- Setup > Initial: Display box
    "Display": "การแสดงผล",
    "Language": "ภาษา",
    "English is the default. Thai shows years in B.E. Menu names and table headers stay in English.":
        "ค่าเริ่มต้นคือ English ภาษาไทยแสดงปีเป็น พ.ศ. ส่วนชื่อเมนูและหัวตารางยังเป็นภาษาอังกฤษ",
    "Example year: {year}": "ตัวอย่างปี: {year}",

    # ---------------------------------------------------------------- Setup > Initial
    "App-wide settings in one place.": "การตั้งค่าทั้งแอปรวมอยู่ที่นี่",
    "Security": "ความปลอดภัย",
    "Change password": "เปลี่ยนรหัสผ่าน",
    "Current password": "รหัสผ่านปัจจุบัน",
    "New password": "รหัสผ่านใหม่",
    "Confirm new password": "ยืนยันรหัสผ่านใหม่",
    "Current password is incorrect.": "รหัสผ่านปัจจุบันไม่ถูกต้อง",
    "New password can't be empty.": "รหัสผ่านใหม่ต้องไม่ว่าง",
    "New password and confirmation don't match.": "รหัสผ่านใหม่กับช่องยืนยันไม่ตรงกัน",
    "Password changed.": "เปลี่ยนรหัสผ่านแล้ว",
    "Device registered for Face ID / Touch ID.": "ลงทะเบียนเครื่องสำหรับ Face ID / Touch ID แล้ว",
    "Registration couldn't be verified -- please try again.": "ตรวจสอบการลงทะเบียนไม่ผ่าน -- กรุณาลองอีกครั้ง",
    "Registration didn't complete: {message} -- please try again.": "การลงทะเบียนไม่สำเร็จ: {message} -- กรุณาลองอีกครั้ง",
    "No device registered yet.": "ยังไม่มีเครื่องที่ลงทะเบียน",
    "Device": "เครื่อง",
    "Registered": "ลงทะเบียนเมื่อ",
    "Unnamed device": "เครื่องไม่มีชื่อ",
    "Device label": "ชื่อเครื่อง",
    "e.g. iPad": "เช่น iPad",
    "Start registration": "เริ่มลงทะเบียน",
    "USD → THB rate": "เรท USD → THB",
    "For the Dashboard (today's rate)": "สำหรับ Dashboard (เรทวันนี้)",
    "Rate in use (THB per USD)": "เรทที่ใช้อยู่ (บาทต่อ USD)",
    "Fixed by you — used until you switch back to live.": "คุณกำหนดเอง -- ใช้ต่อไปจนกว่าจะสลับกลับเป็น Live",
    "Live quote (yfinance) · refreshed {when} ({ago})": "ราคา Live (yfinance) · อัปเดต {when} ({ago})",
    "Live quote unavailable — using the default {rate}.": "ดึงราคา Live ไม่ได้ -- ใช้ค่าเริ่มต้น {rate}",
    "Live quote (auto)": "ราคา Live (อัตโนมัติ)",
    "Fixed rate": "กำหนดเรทเอง",
    "Rate mode": "โหมดเรท",
    "Save fixed rate": "บันทึกเรท",
    "Refresh rate now": "ดึงเรทใหม่ตอนนี้",
    "Fetch a fresh quote now (normally cached for 1 hour).": "ดึงราคาใหม่ตอนนี้ (ปกติเก็บไว้ 1 ชั่วโมง)",
    "For the Tax pages (BOT daily rates)": "สำหรับหน้า Tax (เรท BOT รายวัน)",
    "Tax uses the Bank of Thailand rate of each transaction's date — not today's rate.":
        "หน้า Tax ใช้เรทธนาคารแห่งประเทศไทยของวันที่เกิดแต่ละรายการ -- ไม่ใช่เรทวันนี้",
    "No BOT rates stored yet.": "ยังไม่มีเรท BOT ที่เก็บไว้",
    "Days stored": "จำนวนวันที่เก็บ",
    "Latest date": "วันที่ล่าสุด",
    "Latest rate": "เรทล่าสุด",
    "Source": "แหล่งที่มา",
    "Update BOT rates": "อัปเดตเรท BOT",
    "Download the days after the latest stored date, up to today.": "ดาวน์โหลดวันที่หลังจากวันล่าสุดที่เก็บไว้ จนถึงวันนี้",
    "Already up to date.": "ข้อมูลเป็นปัจจุบันแล้ว",
    "Downloading BOT rates...": "กำลังดาวน์โหลดเรท BOT...",
    "Added {n} day(s).": "เพิ่มแล้ว {n} วัน",
    "No new rates published yet.": "ยังไม่มีเรทใหม่ที่ประกาศ",
    "Couldn't download rates: {error}": "ดาวน์โหลดเรทไม่สำเร็จ: {error}",
    "System": "ระบบ",
    "App version": "เวอร์ชันแอป",
    "Environment": "สภาพแวดล้อม",
    "Database backup": "สำรองฐานข้อมูล",
    "Copies every table into one file you download. Read-only — nothing in the database changes.":
        "คัดลอกทุกตารางเป็นไฟล์เดียวให้ดาวน์โหลด อ่านอย่างเดียว -- ไม่มีอะไรในฐานข้อมูลเปลี่ยน",
    "Backup DB": "สำรองข้อมูล",
    "Backing up the database...": "กำลังสำรองฐานข้อมูล...",
    "Backup ready: {tables} tables, {rows} rows.": "สำรองเสร็จแล้ว: {tables} ตาราง, {rows} แถว",
    "Download backup": "ดาวน์โหลดไฟล์สำรอง",
    "just now": "เมื่อสักครู่",
    "{n} min ago": "{n} นาทีที่แล้ว",
    "{n} h ago": "{n} ชั่วโมงที่แล้ว",

    # ---------------------------------------------------------------- Dashboard
    "Financial Summary Dashboard": "สรุปการเงินของพอร์ต",
    "Duration": "ช่วงเวลา",
    "All": "ทั้งหมด",
    "This Month": "เดือนนี้",
    "Past Week": "สัปดาห์ที่ผ่านมา",
    "Past Month": "เดือนที่ผ่านมา",
    "Past 3 Months": "3 เดือนที่ผ่านมา",
    "Past 6 Months": "6 เดือนที่ผ่านมา",
    "Past Year": "1 ปีที่ผ่านมา",
    "Past 2 Years": "2 ปีที่ผ่านมา",
    "From": "ตั้งแต่",
    "To": "ถึง",
    "Clamped to available data: {start} – {end}.": "ปรับช่วงให้ตรงกับข้อมูลที่มี: {start} – {end}",
    "No data in the selected range.": "ไม่มีข้อมูลในช่วงที่เลือก",
    "Showing **{start} – {end}**": "แสดงข้อมูล **{start} – {end}**",
    "Portfolio Overview": "ภาพรวมพอร์ต",
    "Returns & Performance": "ผลตอบแทนและผลงาน",
    "Income & Dividends": "รายได้และ Dividend",
    "Income": "รายได้",
    "Fees": "ค่าธรรมเนียม",
    "Fees sheet (REG/TAF/CAT/ADR, etc.) + Transactions sheet's Commission column. The Fees tab below only shows the former, so summing just that table will come up short of this figure by however much was paid in trade commissions.":
        "ชีต Fees (REG/TAF/CAT/ADR ฯลฯ) บวกคอลัมน์ Commission ในชีต Transactions แท็บ Fees ด้านล่างแสดงเฉพาะส่วนแรก ถ้ารวมเฉพาะตารางนั้น ยอดจะน้อยกว่าตัวเลขนี้เท่ากับค่าคอมมิชชันที่จ่ายตอนซื้อขาย",
    "Realized P/L + Unrealized P/L + Dividends + Interest + Options ({options}). This is the recommended headline number — it's built from trade prices and holding values, so it isn't affected by how the statement labels cash movements.":
        "Realized P/L + Unrealized P/L + Dividend + ดอกเบี้ย + Options ({options}) เป็นตัวเลขหลักที่แนะนำ เพราะคิดจากราคาซื้อขายและมูลค่าที่ถือ จึงไม่ขึ้นกับว่า statement ตั้งชื่อรายการเงินเข้า/ออกอย่างไร",
    "{value}%/yr annualized": "{value}%/ปี (คิดเป็นรายปี)",
    "Investment Gain/Loss ÷ (Starting Value + Net Deposits) for the selected duration. The annualized figure compounds this rate to a 1-year equivalent so periods of different lengths (YTD, Last 3M, All, etc.) can be compared on the same basis.":
        "Investment Gain/Loss ÷ (Starting Value + Net Deposits) ในช่วงที่เลือก ตัวเลขรายปีแปลงอัตรานี้ให้เทียบเท่า 1 ปี เพื่อเปรียบเทียบช่วงเวลาที่ยาวไม่เท่ากัน (YTD, 3 เดือน, ทั้งหมด ฯลฯ) ได้บนฐานเดียวกัน",
    "No capital base (starting value + net deposits) in this period to compute ROI against.":
        "ไม่มีฐานเงินทุน (starting value + net deposits) ในช่วงนี้ จึงคำนวณ ROI ไม่ได้",
    "Net of the 15% Thai (NRA) withholding tax. Only dividends -- not interest -- are attributed per-symbol in the By Symbol tab below.":
        "หลังหักภาษี ณ ที่จ่าย 15% ของไทย (NRA) เฉพาะ Dividend (ไม่รวมดอกเบี้ย) เท่านั้นที่แยกรายตัวในแท็บ By Symbol ด้านล่าง",
    "Dividends ÷ {n} month(s) in the selected period.": "Dividend ÷ {n} เดือนในช่วงที่เลือก",
    "Cash-sweep/margin interest. This account rarely earns any in real time -- most of its history shows $0 here except a one-time year-end reallocation catching up prior months.":
        "ดอกเบี้ยจาก cash sweep/margin บัญชีนี้แทบไม่ได้ดอกเบี้ยจริงในแต่ละเดือน ส่วนใหญ่จึงแสดง $0 ยกเว้นรายการปรับยอดสิ้นปีครั้งเดียวที่ตามเก็บของเดือนก่อน ๆ",
    "Note: (Portfolio Value − Net Deposits) gives {balance}, which differs from the Investment Gain/Loss above by {diff}. Most of that gap is the average-cost Realized P/L estimate above differing from the broker's own specific-lot ST/LT figures (expected — see the Realized P/L caveat); the remainder is minor rounding accumulated across months. The Investment Gain/Loss figure is the more reliable number for tracking performance.":
        "หมายเหตุ: (Portfolio Value − Net Deposits) ได้ {balance} ซึ่งต่างจาก Investment Gain/Loss ด้านบน {diff} ส่วนต่างส่วนใหญ่มาจาก Realized P/L แบบต้นทุนเฉลี่ยด้านบน ซึ่งไม่ตรงกับตัวเลข ST/LT แยก lot ของโบรกเกอร์ (เป็นเรื่องปกติ -- ดูหมายเหตุของ Realized P/L) ที่เหลือคือเศษปัดเล็กน้อยที่สะสมข้ามเดือน ตัวเลข Investment Gain/Loss เชื่อถือได้มากกว่าสำหรับติดตามผลงาน",
    "Since Last Statement ({month})": "ตั้งแต่ Statement ล่าสุด ({month})",
    "No new activity logged since the last official statement.": "ยังไม่มีรายการใหม่ตั้งแต่ statement ทางการล่าสุด",
    "**{n} trade(s)** — net {amount}": "**{n} รายการซื้อขาย** — สุทธิ {amount}",
    "Realized P/L reflects FIFO matching against your oldest open lot for that symbol.":
        "Realized P/L คิดตามหลัก FIFO โดยจับคู่กับ lot ที่เปิดไว้เก่าที่สุดของตัวนั้น",
    "**{n} dividend/interest row(s)** — total {amount}": "**{n} รายการ Dividend/ดอกเบี้ย** — รวม {amount}",
    "Portfolio Value, Unrealized P/L, and Holdings above stay as of the last official statement -- new positions won't be reflected there until the next one is processed.":
        "Portfolio Value, Unrealized P/L และ Holdings ด้านบนเป็นข้อมูล ณ statement ทางการล่าสุด -- สถานะใหม่จะยังไม่แสดงจนกว่าจะประมวลผล statement ถัดไป",
    "Portfolio Value Over Time": "Portfolio Value ตามช่วงเวลา",
    "Deposits / Withdrawals by Month": "เงินฝาก / เงินถอน รายเดือน",
    "Income Breakdown by Month": "รายได้แยกตามเดือน",
    "Current Allocation ({month})": "สัดส่วนปัจจุบัน ({month})",
    "See the **By Symbol** tab below for holding, P/L, and dividend detail per symbol.":
        "ดูแท็บ **By Symbol** ด้านล่างสำหรับรายละเอียดการถือ, P/L และ Dividend รายตัว",
    "Allocation type breakdown ({month} holdings) -- classify more under Tools → Allocation Type.":
        "สัดส่วนตามประเภท Allocation ({month}) -- จัดประเภทเพิ่มได้ที่ Tools → Allocation Type",
    "{pct}% of holdings": "{pct}% ของที่ถือ",
    "Monthly Dividend (net of 15% withholding tax)": "Dividend รายเดือน (หลังหักภาษี ณ ที่จ่าย 15%)",
    "Avg: {amount}/mo": "เฉลี่ย: {amount}/เดือน",
    "Month": "เดือน",
    "Realized vs Unrealized P/L by Month (est.)": "Realized เทียบ Unrealized P/L รายเดือน (ประมาณการ)",
    "Holding snapshot as of **{latest}**; Realized P/L and Dividends are summed over **{start} – {end}**. Realized P/L is an average-cost estimate and may differ slightly from the broker's official Realized ST/LT figures. Interest income ({interest} in this period) isn't tied to a symbol, so it's excluded from this table but is included in the Investment Gain/Loss KPI above. For **Sold** positions, Market Price and Cost Price show the last values from the month before the position was fully closed, not a live quote.":
        "ภาพรวมที่ถือ ณ **{latest}**; Realized P/L และ Dividend รวมตลอด **{start} – {end}** Realized P/L เป็นการประมาณแบบต้นทุนเฉลี่ย อาจต่างเล็กน้อยจากตัวเลข Realized ST/LT ทางการของโบรกเกอร์ ดอกเบี้ย ({interest} ในช่วงนี้) ไม่ผูกกับ symbol จึงไม่อยู่ในตารางนี้ แต่รวมอยู่ใน Investment Gain/Loss ด้านบนแล้ว สำหรับสถานะที่ **Sold** แล้ว Market Price และ Cost Price เป็นค่าล่าสุดของเดือนก่อนปิดสถานะ ไม่ใช่ราคาปัจจุบัน",
    "Search symbol": "ค้นหา Symbol",
    "Search symbol or name...": "ค้นหา Symbol หรือชื่อ...",
    "Status": "สถานะ",
    "Holding": "ถืออยู่",
    "Sold": "ขายแล้ว",
    "n/a": "ไม่มีข้อมูล",
    "Filter by symbol": "กรองตาม Symbol",
    "Filter by status": "กรองตามสถานะ",

    # ---------------------------------------------------------------- shared baht note
    "today's live quote": "ราคา Live วันนี้",
    "your fixed rate": "เรทที่คุณกำหนด",
    "default rate": "เรทเริ่มต้น",
    "฿ in brackets at {rate} THB/USD ({kind}) · change it in Setup → Initial":
        "เงินบาทในวงเล็บคิดที่ {rate} บาท/USD ({kind}) · เปลี่ยนได้ที่ Setup → Initial",

    # ---------------------------------------------------------------- Record Trade
    "Order details & fees (optional)": "รายละเอียดคำสั่งและค่าธรรมเนียม (ไม่บังคับ)",
    "Order Type (optional)": "ประเภทคำสั่ง (ไม่บังคับ)",
    "Order ID (optional)": "เลขที่คำสั่ง (ไม่บังคับ)",
    "Reserved Fee (SEC+TAF, sell only)": "Reserved Fee (SEC+TAF, เฉพาะฝั่งขาย)",
    "Fee Rebate (coupon, sell only)": "Fee Rebate (คูปอง, เฉพาะฝั่งขาย)",
    "Net commission to be recorded: {amount}": "คอมมิชชันสุทธิที่จะบันทึก: {amount}",
    "Save Trade": "บันทึกรายการซื้อขาย",
    "Symbol is required.": "ต้องระบุ Symbol",
    "Quantity must be greater than 0.": "จำนวนหุ้นต้องมากกว่า 0",
    "Price must be greater than 0.": "ราคาต้องมากกว่า 0",
    "This sells more than you currently hold -- tick the confirmation checkbox above before saving.":
        "รายการนี้ขายมากกว่าที่ถืออยู่ -- ติ๊กช่องยืนยันด้านบนก่อนบันทึก",
    "No ANTHROPIC_API_KEY configured in .streamlit/secrets.toml -- add one, or use Manual Entry instead.":
        "ยังไม่ได้ตั้งค่า ANTHROPIC_API_KEY ใน .streamlit/secrets.toml -- เพิ่มคีย์ หรือใช้ Manual Entry แทน",
    "Couldn't parse this slip: {error}. Try Manual Entry instead.":
        "อ่านสลิปนี้ไม่ได้: {error} ลองใช้ Manual Entry แทน",
    "Trade Date": "วันที่ซื้อขาย",
    "e.g. NVDY": "เช่น NVDY",
    "Side": "ฝั่ง",
    "Buy": "ซื้อ",
    "Sell": "ขาย",
    "Quantity": "จำนวนหุ้น",
    "Executed Price": "ราคาที่ซื้อขายได้",
    "Allocation Type (first trade of this symbol)": "Allocation Type (การซื้อครั้งแรกของ Symbol นี้)",
    "Optional -- classify Dividend/Growth now, or leave as Others and set it later under Tools -> Allocation Type.":
        "ไม่บังคับ -- จัดเป็น Dividend/Growth ตอนนี้ หรือปล่อยเป็น Others แล้วตั้งทีหลังที่ Tools -> Allocation Type",
    "Target % of Sector (optional)": "Target % ของ Sector (ไม่บังคับ)",
    "Optional -- this stock's share of its own Sector's target, not of your whole portfolio (v4.9: targets are now relative to their parent level). Set now, or leave blank and set it later under Analysis -> Target Allocation.":
        "ไม่บังคับ -- สัดส่วนของหุ้นนี้ภายใน Sector ของตัวเอง ไม่ใช่ของพอร์ตทั้งหมด (v4.9: เป้าหมายคิดเทียบกับระดับแม่) ตั้งตอนนี้ หรือเว้นว่างแล้วตั้งทีหลังที่ Analysis -> Target Allocation",
    "💡 Couldn't determine {symbol}'s sector yet, so its effective target can't be estimated here -- it'll compute correctly on Analysis -> Target Allocation once this trade is saved and its profile is captured.":
        "💡 ยังหา Sector ของ {symbol} ไม่ได้ จึงประเมินเป้าหมายที่แท้จริงตรงนี้ไม่ได้ -- จะคำนวณถูกต้องที่ Analysis -> Target Allocation หลังบันทึกรายการนี้และเก็บข้อมูลหุ้นแล้ว",
    "💡 {sector}'s own target isn't set yet (Analysis -> Target Allocation, Section 2) -- until it is, this stock's effective target is $0 regardless of the % above (targets apply top-down).":
        "💡 ยังไม่ได้ตั้งเป้าหมายของ {sector} (Analysis -> Target Allocation ส่วนที่ 2) -- จนกว่าจะตั้ง เป้าหมายที่แท้จริงของหุ้นนี้คือ $0 ไม่ว่า % ข้างบนจะเป็นเท่าไร (เป้าหมายคิดจากบนลงล่าง)",
    "💡 To hit a {pct} target of {sector}: ≈ {amount} ≈ {shares} shares at your entered price of {price}":
        "💡 ถึงเป้า {pct} ของ {sector}: ≈ {amount} ≈ {shares} หุ้น ที่ราคาที่คุณกรอก {price}",
    "💡 To hit a {pct} target of {sector}: ≈ {amount}":
        "💡 ถึงเป้า {pct} ของ {sector}: ≈ {amount}",
    "🎯 Actual {actual}% → Target {target}% ({parent}% of its Sector) → Δ {delta}% → **{status}** → {action} → Trade {trade}":
        "🎯 Actual {actual}% → Target {target}% ({parent}% ของ Sector) → Δ {delta}% → **{status}** → {action} → Trade {trade}",
    "No shares left after this trade.": "ไม่เหลือหุ้นหลังรายการนี้",
    "— (no cached price)": "— (ไม่มีราคาที่เก็บไว้)",
    "Shares": "จำนวนหุ้น",
    "Avg cost": "ต้นทุนเฉลี่ย",
    "Cost basis": "ต้นทุนรวม",
    "P/L at cached price": "กำไร/ขาดทุนที่ราคาที่เก็บไว้",
    "Current position": "สถานะปัจจุบัน",
    "No current position in {symbol}.": "ไม่มีสถานะใน {symbol}",
    "After this buy (not saved yet)": "หลังซื้อครั้งนี้ (ยังไม่บันทึก)",
    "After this sell (not saved yet)": "หลังขายครั้งนี้ (ยังไม่บันทึก)",
    "Current position: **{qty} shares** of {symbol} at avg cost **{avg}/share** (cost basis {basis})":
        "สถานะปัจจุบัน: **{qty} หุ้น** ของ {symbol} ต้นทุนเฉลี่ย **{avg}/หุ้น** (ต้นทุนรวม {basis})",
    "gain": "กำไร",
    "loss": "ขาดทุน",
    "Estimated Realized P/L: **{amount}** ({sign}, excludes commission/fees)":
        "Realized P/L โดยประมาณ: **{amount}** ({sign}, ไม่รวมคอมมิชชัน/ค่าธรรมเนียม)",
    "You only hold {qty} shares of {symbol} -- this would sell more than you have.":
        "คุณถือ {symbol} อยู่แค่ {qty} หุ้น -- รายการนี้จะขายมากกว่าที่มี",
    "I understand this sells more than my current holding -- save anyway":
        "ฉันเข้าใจว่าขายมากกว่าที่ถืออยู่ -- บันทึกต่อ",
    "Slip screenshot": "ภาพสลิป",
    "Parse Slip": "อ่านสลิป",
    "Slip parsed -- review the fields above (Trade Date/Symbol/Side/Quantity/Price), then confirm.":
        "อ่านสลิปแล้ว -- ตรวจช่องด้านบน (วันที่/Symbol/ฝั่ง/จำนวน/ราคา) แล้วกดยืนยัน",
    "Trade date wasn't visible on this slip -- defaulted to today. Please set it manually above.":
        "สลิปนี้มองไม่เห็นวันที่ -- ใช้วันนี้แทน กรุณาตั้งวันที่เองด้านบน",
    "Upload a slip image and click Parse Slip to get started.":
        "อัปโหลดภาพสลิปแล้วกด อ่านสลิป เพื่อเริ่ม",
    "Saved: {side} {qty} {symbol} @ {price}": "บันทึกแล้ว: {side} {qty} {symbol} @ {price}",
    "Trades logged through this page (manual or slip upload). To fix a mistake, delete the row and re-enter it.":
        "รายการที่บันทึกผ่านหน้านี้ (กรอกเองหรืออัปโหลดสลิป) ถ้าผิด ให้ลบแถวแล้วกรอกใหม่",
    "No manual or slip-uploaded trades logged yet.": "ยังไม่มีรายการที่กรอกเองหรือจากสลิป",
    "Delete": "ลบ",
    "Yes, delete": "ใช่ ลบเลย",
    "Delete this {side} of {qty} {symbol} on {date}?": "ลบรายการ {side} {qty} {symbol} เมื่อ {date} นี้?",
    "Realized P/L reflects FIFO matching against your oldest open lot for that symbol.":
        "Realized P/L คิดแบบ FIFO จับคู่กับล็อตที่เปิดมานานที่สุดของ Symbol นั้น",
    # ---------------------------------------------------------------- Record Dividend
    "Enter one or more rows (e.g. several dividends posted the same day), then Save all rows. Gross Amount and Withholding Tax should match the two separate lines Dime! shows for each dividend -- Net is computed automatically. Leave Withholding Tax at 0 when there's no separate tax line (e.g. Capital Distribution). Leave Symbol blank for Interest.":
        "กรอกหนึ่งแถวหรือมากกว่า (เช่น ปันผลหลายตัวที่เข้าวันเดียวกัน) แล้วกด บันทึกทุกแถว ช่อง Gross Amount และ Withholding Tax ควรตรงกับสองบรรทัดที่ Dime! แสดงของปันผลแต่ละรายการ -- Net คำนวณให้อัตโนมัติ ถ้าไม่มีบรรทัดภาษีแยก (เช่น Capital Distribution) ให้ Withholding Tax เป็น 0 และเว้น Symbol ว่างสำหรับ Interest",
    "Pick from symbols you've traded. Leave blank for Interest. If a symbol is missing, record its trade in Record Trade first.":
        "เลือกจาก Symbol ที่เคยซื้อขาย เว้นว่างสำหรับ Interest ถ้าไม่มี Symbol ที่ต้องการ ให้บันทึกรายการซื้อขายที่ Record Trade ก่อน",
    "The dividend/distribution amount before tax, as shown in Dime!":
        "ยอดปันผล/เงินแจกก่อนหักภาษี ตามที่ Dime! แสดง",
    "The separate 'Dividend Withholding Tax' line Dime! shows, if any. Leave at 0 if there isn't one.":
        "บรรทัด 'Dividend Withholding Tax' ที่ Dime! แสดงแยก (ถ้ามี) ถ้าไม่มีให้เป็น 0",
    "Save all rows": "บันทึกทุกแถว",
    "Row {row}: Symbol is required for {entry_type} (only Interest can be left blank).":
        "แถวที่ {row}: {entry_type} ต้องระบุ Symbol (เฉพาะ Interest ที่เว้นว่างได้)",
    "No complete rows to save -- fill in Date, Entry Type, and a non-zero Gross Amount.":
        "ไม่มีแถวที่กรอกครบให้บันทึก -- กรอก Date, Entry Type และ Gross Amount ที่ไม่เป็น 0",
    "Saved {n} row(s):": "บันทึกแล้ว {n} แถว:",
    "Filter by category": "กรองตามหมวด",
    "View": "มุมมอง",
    "Recent list": "รายการล่าสุด",
    "Matrix": "ตาราง Matrix",
    "Dividends logged through this page. To fix a mistake, delete the row and re-enter it.":
        "ปันผลที่บันทึกผ่านหน้านี้ ถ้าผิด ให้ลบแถวแล้วกรอกใหม่",
    "No manually-logged dividends yet.": "ยังไม่มีปันผลที่กรอกเอง",
    "No manually-logged dividends in the \"{category}\" category yet.":
        "ยังไม่มีปันผลที่กรอกเองในหมวด \"{category}\"",
    "Delete this {entry_type} of {amount} for {symbol} on {date}?":
        "ลบ {entry_type} {amount} ของ {symbol} เมื่อ {date} นี้?",
    "No dividends logged yet.": "ยังไม่มีปันผลที่บันทึก",
    "No dividends in the \"{category}\" category yet.": "ยังไม่มีปันผลในหมวด \"{category}\"",

    # ---- step 5: Stock Monitor / Option Monitor / Rebalance / Target Allocation
    'Refresh now':
        'รีเฟรชตอนนี้',
    'Fetch the latest live data from yfinance now (normal page loads read from the database instead).':
        'ดึงข้อมูลสดล่าสุดจาก yfinance ตอนนี้ (การเปิดหน้าปกติจะอ่านจากฐานข้อมูลแทน)',
    'Filter by type':
        'กรองตามประเภท',
    'Category Summary — {a}':
        'สรุปตามหมวด — {a}',
    '**Holdings & Valuation**':
        '**การถือครองและมูลค่า**',
    '**Dividend Projections**':
        '**ประมาณการปันผล**',
    '**Total Return**':
        '**ผลตอบแทนรวม**',
    'Showing {a} of {b} symbols. On Overall/Reference Lines/Highlight, click a row\'s Action cell ("view →") to open that symbol\'s price chart with its Support/Resistance levels drawn.':
        'แสดง {a} จาก {b} Symbol ในแท็บ Overall/Reference Lines/Highlight คลิกช่อง Action ของแถว ("view →") เพื่อเปิดกราฟราคาของ Symbol นั้นพร้อมเส้น Support/Resistance',
    'What do these numbers mean?':
        'ตัวเลขเหล่านี้หมายถึงอะไร?',
    'Live market data for every symbol you currently hold, filterable by Category (Dividend/Growth/Others). Weight % is each symbol\'s share of your whole portfolio; Category Weight % is its share of just its own Dividend/Growth/Others group. Cost per Share and Total Cost are computed live from your full trade history (FIFO lot accounting) -- a different, live number from Dashboard\'s snapshot-based Cost Price. Unrealized % follows that same live FIFO cost basis. Expected Div per Year/Month are Total Market Value x % Div per Year, net of the 15% Thai withholding tax (matching Dashboard\'s own Dividends KPI convention) -- the actual cash expected from your position size, not a gross per-share rate; % Div per Year itself stays gross, computed from actual trailing-12-month payouts (not yfinance\'s often-blank-for-ETFs dividendRate). v4.5.1 -- profile data (Description/Sector/Beta/Dividends/90D history) is read straight from the database on every load, not fetched live -- click "Refresh now" below to pull fresh values from yfinance.':
        'ข้อมูลตลาดสดของทุก Symbol ที่คุณถืออยู่ กรองตามหมวด (Dividend/Growth/Others) ได้ Weight % คือสัดส่วนของ Symbol นั้นในพอร์ตทั้งหมด ส่วน Category Weight % คือสัดส่วนเฉพาะภายในกลุ่ม Dividend/Growth/Others ของตัวเอง Cost per Share และ Total Cost คำนวณสดจากประวัติซื้อขายทั้งหมด (บัญชีล็อตแบบ FIFO) ซึ่งเป็นตัวเลขสดที่ต่างจาก Cost Price แบบ snapshot ของ Dashboard Unrealized % ใช้ต้นทุน FIFO สดเดียวกัน Expected Div per Year/Month คือ Total Market Value × % Div per Year หลังหักภาษีหัก ณ ที่จ่ายไทย 15% (ตามแบบ KPI Dividends ของ Dashboard) -- เป็นเงินสดที่คาดว่าจะได้จากขนาดสถานะของคุณ ไม่ใช่อัตราต่อหุ้นแบบ gross ส่วน % Div per Year ยังเป็น gross คำนวณจากเงินปันผลจริงย้อนหลัง 12 เดือน (ไม่ใช้ dividendRate ของ yfinance ที่มักว่างสำหรับ ETF) v4.5.1 -- ข้อมูลโปรไฟล์ (Description/Sector/Beta/Dividends/ประวัติ 90 วัน) อ่านจากฐานข้อมูลทุกครั้งที่เปิดหน้า ไม่ได้ดึงสด -- กด "รีเฟรชตอนนี้" ด้านล่างเพื่อดึงค่าใหม่จาก yfinance',
    'No profile data captured yet for any symbol -- click "Refresh now" above.':
        'ยังไม่มีข้อมูลโปรไฟล์ของ Symbol ใดเลย -- กด "รีเฟรชตอนนี้" ด้านบน',
    'Data last refreshed: {a} ({b})':
        'ข้อมูลรีเฟรชล่าสุด: {a} ({b})',
    "{a} symbol(s) couldn't be fetched live just now (likely a temporary yfinance/Yahoo issue) -- showing the last successfully captured values for those instead. Symbol/Category/Quantity/Cost columns are unaffected (they don't come from yfinance).":
        'ดึงสดไม่ได้ {a} Symbol เมื่อครู่ (น่าจะเป็นปัญหาชั่วคราวของ yfinance/Yahoo) -- จึงแสดงค่าล่าสุดที่เก็บไว้สำเร็จแทน คอลัมน์ Symbol/Category/Quantity/Cost ไม่กระทบ (ไม่ได้มาจาก yfinance)',
    "{a} symbol(s)' Analyst Target couldn't be fetched live just now -- showing the last successfully captured value for those instead.":
        'ดึง Analyst Target สดของ {a} Symbol ไม่ได้เมื่อครู่ -- จึงแสดงค่าล่าสุดที่เก็บไว้สำเร็จแทน',
    '{a} symbol(s) unresolved ({b}) -- excluded from Total Market Value, Unrealized %, and Total Div/Yr above; Total Cost still includes them.':
        '{a} Symbol หาข้อมูลไม่ได้ ({b}) -- ไม่นับใน Total Market Value, Unrealized % และ Total Div/Yr ด้านบน ส่วน Total Cost ยังรวมอยู่',
    '⚠ Oldest: {a}, captured {b} ({c})':
        '⚠ เก่าสุด: {a} เก็บเมื่อ {b} ({c})',
    'What does this page do?':
        'หน้านี้ทำอะไร?',
    "Record option trades (manually or from a trade-confirmation screenshot), see which contracts are still open, which have closed, and your overall win rate and realized P/L. Doesn't record a stock trade -- if a contract gets exercised/assigned, log that separately on Record Trade.":
        'บันทึกรายการซื้อขาย option (กรอกเองหรือจากภาพยืนยันรายการ) ดูว่าสัญญาไหนยังเปิดอยู่ สัญญาไหนปิดแล้ว รวมถึงอัตราชนะและ Realized P/L โดยรวม หน้านี้ไม่บันทึกการซื้อขายหุ้น -- ถ้าสัญญาถูก exercise/assign ให้บันทึกแยกที่ Record Trade',
    'Duration':
        'ช่วงเวลา',
    'How':
        'วิธี',
    'This trade':
        'รายการนี้',
    'Open: this is the first leg of a new position (buying or selling to start it). Close: this closes some or all of an existing open position.':
        'Open: เป็นขาแรกของสถานะใหม่ (ซื้อหรือขายเพื่อเปิด) Close: ปิดสถานะที่เปิดอยู่บางส่วนหรือทั้งหมด',
    'Save option trade':
        'บันทึกรายการ option',
    'Type':
        'ประเภท',
    'Expiration date':
        'วันหมดอายุ',
    'Side':
        'ฝั่ง',
    'Trade date':
        'วันที่ซื้อขาย',
    'Saved: {a} to {b} {c} {d} @ ${e}':
        'บันทึกแล้ว: {a} to {b} {c} {d} @ ${e}',
    'Order Information screenshot':
        'ภาพ Order Information',
    'No open option positions in this range.':
        'ไม่มีสถานะ option ที่เปิดอยู่ในช่วงนี้',
    'Cost/Credit is the known cash flow from opening (paid for a Long, collected for a Short). Est. P/L/% P/L stay blank for a genuinely still-open position -- no live option-pricing feed to value it against -- and only appear once it resolves (closed or expired).':
        'Cost/Credit คือกระแสเงินสดที่รู้แน่นอนตอนเปิด (จ่ายสำหรับ Long, ได้รับสำหรับ Short) Est. P/L และ % P/L จะว่างสำหรับสถานะที่ยังเปิดอยู่จริง -- ไม่มีราคา option สดให้ประเมิน -- และจะแสดงเมื่อสถานะสิ้นสุด (ปิดหรือหมดอายุ)',
    'No closed option round trips in this range.':
        'ไม่มี round trip ของ option ที่ปิดแล้วในช่วงนี้',
    'Fees (optional)':
        'ค่าธรรมเนียม (ไม่บังคับ)',
    'From':
        'จาก',
    'Price / contract (USD)':
        'ราคา / สัญญา (USD)',
    'Parse screenshot':
        'อ่านภาพ',
    'Screenshot parsed -- review the fields above (and pick Open/Close below), then confirm.':
        'อ่านภาพแล้ว -- ตรวจช่องด้านบน (และเลือก Open/Close ด้านล่าง) แล้วกดยืนยัน',
    'Upload a screenshot and click Parse screenshot to get started.':
        'อัปโหลดภาพแล้วกด อ่านภาพ เพื่อเริ่ม',
    'Filter by contract or underlying':
        'กรองตามสัญญาหรือ Underlying',
    'e.g. "MNST" or "MNST $20 Call"':
        'เช่น "MNST" หรือ "MNST $20 Call"',
    "Trade date wasn't visible on this slip -- defaulted to today. Please set it manually above.":
        'สลิปนี้มองไม่เห็นวันที่ -- ใช้วันนี้แทน กรุณาตั้งวันที่เองด้านบน',
    'History':
        'ประวัติ',
    'Delete':
        'ลบ',
    'Delete this {a} open trade ({b})?':
        'ลบรายการเปิด {a} นี้ ({b})?',
    'Yes, delete':
        'ใช่ ลบเลย',
    'Delete this {a} closing trade ({b})? The matched contracts will return to Open Positions.':
        'ลบรายการปิด {a} นี้ ({b})? สัญญาที่จับคู่ไว้จะกลับไปอยู่ใน Open Positions',
    'e.g. MNST':
        'เช่น MNST',
    'Bypass the cache and re-fetch live prices.':
        'ข้ามแคชและดึงราคาสดใหม่',
    'Last refreshed: {a}':
        'รีเฟรชล่าสุด: {a}',
    "Decide how to split new money across your Dividend-classified holdings. Set a \\$ amount below, then edit each stock's % of that amount in the table and click Save changes when you're happy with it -- % allocated tracks against that \\$ amount, not your whole portfolio. Nothing is bought automatically here -- use Record Trade for the actual purchase, then come back and tick Bought. Your saved plan stays here until every row is ticked Bought, at which point it clears and a fresh one starts.":
        'ตัดสินใจว่าจะแบ่งเงินใหม่ให้หุ้นกลุ่ม Dividend ที่คุณถืออยู่อย่างไร ตั้งจำนวน \\$ ด้านล่าง แล้วแก้ % ของแต่ละตัวในตาราง และกด Save changes เมื่อพอใจ -- % allocated คิดเทียบกับจำนวน \\$ นั้น ไม่ใช่พอร์ตทั้งหมด หน้านี้ไม่ซื้ออะไรให้อัตโนมัติ -- ใช้ Record Trade สำหรับการซื้อจริง แล้วกลับมาติ๊ก Bought แผนที่บันทึกไว้จะอยู่ที่นี่จนกว่าทุกแถวจะติ๊ก Bought จากนั้นจะล้างและเริ่มแผนใหม่',
    "{a} symbol(s) couldn't be fetched live just now (likely a temporary yfinance/Yahoo issue) -- showing the last successfully captured values for those instead.":
        'ดึงสดไม่ได้ {a} Symbol เมื่อครู่ (น่าจะเป็นปัญหาชั่วคราวของ yfinance/Yahoo) -- จึงแสดงค่าล่าสุดที่เก็บไว้สำเร็จแทน',
    'No Dividend-classified symbols currently held -- classify some in Allocation Type first.':
        'ยังไม่มี Symbol ที่จัดเป็น Dividend ในพอร์ต -- ไปจัดหมวดที่ Allocation Type ก่อน',
    'Summary':
        'สรุป',
    "Reflects your last-saved amount and allocation, not what you're mid-typing below -- click Save changes in the table to update these.":
        'แสดงจำนวนและการจัดสรรที่บันทึกล่าสุด ไม่ใช่สิ่งที่คุณกำลังพิมพ์ด้านล่าง -- กด Save changes ในตารางเพื่ออัปเดต',
    'Amount to invest':
        'จำนวนเงินที่จะลงทุน',
    '$ amount to invest':
        'จำนวนเงินที่จะลงทุน (\\$)',
    'Saves immediately when changed -- unlike the table below, no Save button needed here.':
        'บันทึกทันทีที่เปลี่ยน -- ไม่เหมือนตารางด้านล่าง ไม่ต้องกด Save ที่นี่',
    'Allocate across your dividend stocks':
        'จัดสรรให้หุ้นปันผลของคุณ',
    "Edit % Reinvest and tick Bought? for any rows you like, then click Save changes to apply them. Bought? is just a reminder -- it doesn't insert a trade; record the real purchase yourself via Record Trade. Analyze is the only tab you can edit -- Overview/Weight/Dividend Impact/Performance are read-only views of the same data.":
        'แก้ % Reinvest และติ๊ก Bought? ตามต้องการ แล้วกด Save changes เพื่อใช้ Bought? เป็นเพียงตัวเตือน -- ไม่ได้สร้างรายการซื้อขาย ให้บันทึกการซื้อจริงเองที่ Record Trade Analyze เป็นแท็บเดียวที่แก้ได้ -- Overview/Weight/Dividend Impact/Performance เป็นมุมมองอ่านอย่างเดียวของข้อมูลเดียวกัน',
    'Reset plan':
        'ล้างแผน',
    'Abandons this plan (amount, %s, and bought ticks) without requiring every row to be bought first.':
        'ยกเลิกแผนนี้ (จำนวนเงิน, % และเครื่องหมาย bought) โดยไม่ต้องซื้อครบทุกแถวก่อน',
    'Quick THB → USD calculator':
        'เครื่องคิดเลข THB → USD แบบเร็ว',
    'THB amount':
        'จำนวนเงินบาท',
    'Rate (USD → THB)':
        'เรท (USD → THB)',
    'Pre-filled from a live quote (yfinance); edit freely if you want a different rate.':
        'ใส่ล่วงหน้าจากราคาสด (yfinance) แก้ได้อิสระถ้าต้องการเรทอื่น',
    'Enter a rate above 0 to convert.':
        'ใส่เรทที่มากกว่า 0 เพื่อแปลงค่า',
    'Applies every % Reinvest and Bought? edit above.':
        'ใช้การแก้ % Reinvest และ Bought? ทั้งหมดด้านบน',
    'No changes to save.':
        'ไม่มีอะไรให้บันทึก',
    "Compares your current holdings against targets you set at three levels -- category, sector, and stock -- and flags each one: **Over target** (more than 2 points above) means sell down, **Hit target** (within 2 points either way) means hold, **Short target** (more than 2 points below) means buy more, and **Untargeted** means nobody's set a target anywhere in this row's chain yet -- not a verdict, just a reminder to configure it, shown instead of guessing against an implicit 0%. **Category** targets are a % of your whole portfolio; **Sector** targets are a % of their own Category; **Stock** targets are a % of their own Sector -- multiply down the chain to reach a stock's real, whole-portfolio target (shown as **Target %** everywhere below; the raw number you type into Sections 2/3 is **Target % of Parent**). Set targets top-down: a category with no target set makes everything under it read Untargeted too, even if you've filled in its sector/stock splits -- an explicit 0% is treated as a real decision, not the same as never setting one. Sector and stock targets don't have to sum to exactly 100% of their parent; the running totals shown below are informational, not enforced. Unlike Rebalance & Reallocate (which only decides where new cash goes), this page covers your whole portfolio and will tell you to sell.":
        'เทียบการถือครองปัจจุบันกับเป้าหมายที่คุณตั้งไว้สามระดับ -- category, sector และ stock -- และติดสถานะแต่ละตัว: **Over target** (เกินเป้ามากกว่า 2 จุด) = ควรขาย, **Hit target** (ห่างไม่เกิน 2 จุด) = ถือ, **Short target** (ต่ำกว่าเป้ามากกว่า 2 จุด) = ควรซื้อเพิ่ม และ **Untargeted** = ยังไม่มีใครตั้งเป้าหมายที่ใดในสายของแถวนี้ -- ไม่ใช่คำตัดสิน เป็นแค่ตัวเตือนให้ตั้งค่า แทนการเดาเทียบกับ 0% เป้าหมาย **Category** เป็น % ของพอร์ตทั้งหมด เป้าหมาย **Sector** เป็น % ของ Category ของตัวเอง เป้าหมาย **Stock** เป็น % ของ Sector ของตัวเอง -- คูณลงมาตามสายเพื่อได้เป้าหมายจริงเทียบพอร์ตทั้งหมดของหุ้น (แสดงเป็น **Target %** ทั้งหน้า ส่วนตัวเลขที่พิมพ์ในส่วนที่ 2/3 คือ **Target % of Parent**) ตั้งเป้าหมายจากบนลงล่าง: category ที่ไม่ได้ตั้งเป้า ทำให้ทุกอย่างใต้มันเป็น Untargeted ด้วย แม้จะกรอกสัดส่วน sector/stock ไว้แล้ว -- 0% ที่ระบุชัดเจนถือเป็นการตัดสินใจจริง ไม่เหมือนการไม่เคยตั้ง เป้าหมาย sector และ stock ไม่จำเป็นต้องรวมได้ 100% ของแม่พอดี ยอดรวมที่แสดงด้านล่างเป็นข้อมูลประกอบ ไม่บังคับ ต่างจาก Rebalance & Reallocate (ที่ตัดสินแค่ว่าเงินใหม่ไปที่ไหน) หน้านี้ครอบคลุมพอร์ตทั้งหมดและจะบอกให้ขายด้วย',
    'No currently-held stocks (quantity > 0) -- nothing to track yet.':
        'ยังไม่มีหุ้นที่ถืออยู่ (quantity > 0) -- ยังไม่มีอะไรให้ติดตาม',
    'Market data as of: {a}':
        'ข้อมูลตลาด ณ: {a}',
    '1. Category Targets':
        '1. เป้าหมาย Category',
    'Saves automatically as you type -- no Save button needed.':
        'บันทึกอัตโนมัติขณะพิมพ์ -- ไม่ต้องกด Save',
    'Sum of category targets: **{a}%**':
        'ผลรวมเป้าหมาย category: **{a}%**',
    '**Filter by category** *(scopes both Sector Targets and Stock Targets below)*':
        '**กรองตามหมวด** *(ใช้กับทั้ง Sector Targets และ Stock Targets ด้านล่าง)*',
    'Filter by category':
        'กรองตามหมวด',
    '2. Sector Targets':
        '2. เป้าหมาย Sector',
    "Sectors are read automatically from your holdings' Yahoo Finance classification -- only sectors you actually hold appear here.":
        'Sector อ่านอัตโนมัติจากการจัดประเภทของ Yahoo Finance ของหุ้นที่คุณถือ -- แสดงเฉพาะ sector ที่คุณถืออยู่จริง',
    '3. Stock Targets':
        '3. เป้าหมาย Stock',
    'Scoped to symbols you currently hold. A symbol with no target set defaults to 0%.':
        'จำกัดเฉพาะ Symbol ที่คุณถืออยู่ Symbol ที่ไม่ได้ตั้งเป้าจะเป็น 0%',
    'Filtered to **{a}** -- change this in the filter above Section 2.':
        'กรองเหลือ **{a}** -- เปลี่ยนได้ที่ตัวกรองเหนือส่วนที่ 2',
    '4. Actual vs Target':
        '4. จริง vs เป้าหมาย',
    '*(Live -- updates as you edit. Not yet saved until you click Save changes.)*':
        '*(สด -- อัปเดตตามที่คุณแก้ ยังไม่บันทึกจนกว่าจะกด Save changes)*',
    "*(Reflects your last Save, not what you're typing above -- Save changes to update this.)*":
        '*(แสดงการบันทึกล่าสุด ไม่ใช่สิ่งที่คุณกำลังพิมพ์ด้านบน -- กด Save changes เพื่ออัปเดต)*',
    '{a} symbol(s) failed to refresh -- showing last known price.':
        'รีเฟรช {a} Symbol ไม่สำเร็จ -- แสดงราคาล่าสุดที่รู้',
    "Price fetch failed/unavailable for: {a} -- excluded from the total below, which slightly overstates every other symbol's Actual %.":
        'ดึงราคาไม่สำเร็จ/ไม่มีของ: {a} -- ไม่นับในยอดรวมด้านล่าง ซึ่งทำให้ Actual % ของ Symbol อื่นสูงเกินจริงเล็กน้อย',
    'Actual Weight % across all holdings: **{a}%** (should be ≈100%)':
        'Actual Weight % รวมทุกการถือครอง: **{a}%** (ควรได้ ≈100%)',
    '{a} target %':
        'เป้าหมาย % ของ {a}',
    'Updated {a} sector target(s).':
        'อัปเดตเป้าหมาย sector แล้ว {a} รายการ',
    'Updated {a} symbol(s).':
        'อัปเดต {a} Symbol แล้ว',
    '**Sector breakdown**':
        '**แยกตาม Sector**',
    '**Stock detail**':
        '**รายละเอียด Stock**',
    'Sum of sector targets in {a}: **{b}%** of this category (should be ≈100%)':
        'ผลรวมเป้าหมาย sector ใน {a}: **{b}%** ของ category นี้ (ควรได้ ≈100%)',
    'Target: {a}% · Δ {b}pp':
        'เป้าหมาย: {a}% · Δ {b}pp',

    # ---- step 5 extras
    'Weight % by Sector / Asset Class -- {a}': 'Weight % ตาม Sector / Asset Class -- {a}',
    'Weight % by Symbol -- {a}': 'Weight % ตาม Symbol -- {a}',
    'Monthly Dividend -- {a} (net of 15% withholding tax)': 'ปันผลรายเดือน -- {a} (สุทธิหลังหักภาษี ณ ที่จ่าย 15%)',
    'Avg: ${a}/mo': 'เฉลี่ย: ${a}/เดือน',
    'Existing weight by symbol': 'น้ำหนักเดิมตาม Symbol',
    'New weight by symbol': 'น้ำหนักใหม่ตาม Symbol',
    'Existing weight by sector/asset class': 'น้ำหนักเดิมตาม sector/asset class',
    'New weight by sector/asset class': 'น้ำหนักใหม่ตาม sector/asset class',
    'Actual Weight by Category': 'น้ำหนักจริงตาม Category',
    'Target Weight by Category': 'น้ำหนักเป้าหมายตาม Category',
    'Actual Weight by Sector ({a})': 'น้ำหนักจริงตาม Sector ({a})',
    'Target Weight by Sector ({a})': 'น้ำหนักเป้าหมายตาม Sector ({a})',
    'Manual entry': 'กรอกเอง',
    'Upload screenshot': 'อัปโหลดภาพ',
    '{a} minutes ago': '{a} นาทีที่แล้ว',
    '{a} minute ago': '{a} นาทีที่แล้ว',
    '{a} hours ago': '{a} ชั่วโมงที่แล้ว',
    '{a} hour ago': '{a} ชั่วโมงที่แล้ว',
    '{a} days ago': '{a} วันที่แล้ว',
    '{a} day ago': '{a} วันที่แล้ว',

    # ---- step 6: Fundamentals / Trendline / Reconciliation / Allocation Type / Backup / login
    'Refresh now':
        'รีเฟรชตอนนี้',
    'Fetch the latest live data from yfinance now (normal page loads read from the database instead).':
        'ดึงข้อมูลสดล่าสุดจาก yfinance ตอนนี้ (การเปิดหน้าปกติจะอ่านจากฐานข้อมูลแทน)',
    'Data last refreshed: {a}':
        'ข้อมูลรีเฟรชล่าสุด: {a}',
    'Valuation — Analyst Target':
        'การประเมินมูลค่า — Analyst Target',
    'What does this page do?':
        'หน้านี้ทำอะไร?',
    "Shows one holding's real income statement, balance sheet, and cash flow (straight from yfinance, annual or quarterly via the View toggle below), plus an Analyst Target valuation -- the current price compared against sell-side analysts' own real price targets, not a value this app computes itself.":
        'แสดงงบกำไรขาดทุน งบดุล และงบกระแสเงินสดจริงของหุ้นหนึ่งตัวที่คุณถืออยู่ (ตรงจาก yfinance รายปีหรือรายไตรมาสตามปุ่ม View ด้านล่าง) พร้อมการประเมินมูลค่าแบบ Analyst Target -- ราคาปัจจุบันเทียบกับราคาเป้าหมายจริงของนักวิเคราะห์ ไม่ใช่มูลค่าที่แอปนี้คำนวณเอง',
    'No current holdings to pick from -- search any symbol below instead.':
        'ไม่มีหุ้นที่ถืออยู่ให้เลือก -- ค้นหา Symbol อื่นด้านล่างแทน',
    'Filter by type':
        'กรองตามประเภท',
    "Couldn't fetch fundamentals for {a}.":
        'ดึงข้อมูลพื้นฐานของ {a} ไม่ได้',
    "{a} couldn't be fetched live just now (likely a temporary yfinance/Yahoo issue) -- showing the last successfully captured values instead.":
        'ดึง {a} สดไม่ได้เมื่อครู่ (น่าจะเป็นปัญหาชั่วคราวของ yfinance/Yahoo) -- จึงแสดงค่าล่าสุดที่เก็บไว้สำเร็จแทน',
    "Statements reported in {a}, quote priced in {b}. Per-share figures and raw statement totals below aren't directly comparable to the trading price without a currency conversion.":
        'งบการเงินรายงานเป็น {a} แต่ราคาตลาดเป็น {b} ตัวเลขต่อหุ้นและยอดรวมในงบด้านล่างเทียบกับราคาซื้อขายตรงๆ ไม่ได้ถ้าไม่แปลงสกุลเงิน',
    'Summary of Health':
        'สรุปสุขภาพ',
    'Not enough quarterly history yet to rate (need at least 4 quarters on file).':
        'ประวัติรายไตรมาสยังไม่พอให้ให้คะแนน (ต้องมีอย่างน้อย 4 ไตรมาส)',
    'No analyst coverage.':
        'ไม่มีนักวิเคราะห์ติดตาม',
    'No financial statements available for this symbol (likely an ETF or fund).':
        'ไม่มีงบการเงินของ Symbol นี้ (น่าจะเป็น ETF หรือกองทุน)',
    'Key ratios':
        'อัตราส่วนสำคัญ',
    'No data available for this statement.':
        'ไม่มีข้อมูลของงบนี้',
    'What do these line items mean?':
        'รายการในงบเหล่านี้หมายถึงอะไร?',
    'No current holdings in the {a} category.':
        'ไม่มีหุ้นที่ถืออยู่ในหมวด {a}',
    'Symbol (your holdings)':
        'Symbol (หุ้นที่คุณถือ)',
    'View':
        'มุมมอง',
    'Company Profile':
        'โปรไฟล์บริษัท',
    "Based on the latest quarter's raw figures, not annualized -- Return on Equity and margins will read smaller than the annual view.":
        'อิงตัวเลขดิบของไตรมาสล่าสุด ไม่ได้ปรับเป็นรายปี -- Return on Equity และอัตรากำไรจะดูน้อยกว่ามุมมองรายปี',
    'View all line items ({a} more)':
        'ดูทุกรายการ (อีก {a} รายการ)',
    'Values as reported by Yahoo Finance, in their native units (not reformatted) -- dollar amounts, per-share figures, and share counts may appear side by side.':
        'ค่าตามที่ Yahoo Finance รายงาน ในหน่วยเดิม (ไม่จัดรูปแบบใหม่) -- จำนวนเงินดอลลาร์ ตัวเลขต่อหุ้น และจำนวนหุ้นอาจปนกัน',
    'Change shown as':
        'แสดงการเปลี่ยนแปลงเป็น',
    '**Overall: {a}**':
        '**ภาพรวม: {a}**',
    'Or look up any other symbol':
        'หรือค้นหา Symbol อื่น',
    'e.g. AAPL':
        'เช่น AAPL',
    'Not limited to your current holdings -- any ticker yfinance can resolve.':
        'ไม่จำกัดเฉพาะหุ้นที่คุณถือ -- Ticker ใดก็ได้ที่ yfinance หาเจอ',
    'No single red measure -- the verdict reflects several middling readings.':
        'ไม่มีตัวชี้วัดสีแดงตัวเดียว -- ผลสรุปมาจากค่ากลางๆ หลายตัว',
    'Not rated for this kind of statement.':
        'ไม่ให้คะแนนสำหรับงบประเภทนี้',
    'Price data last refreshed: {a}':
        'ข้อมูลราคารีเฟรชล่าสุด: {a}',
    'Auto-draws "Reference Lines" -- support/resistance levels picked from real swing highs and lows (where price has actually reversed), chosen by proximity to the CURRENT price rather than a fixed cost-basis formula. Up to 2 above price (resistance, red) and 2 below (support, green); a side with nothing nearby simply shows no line -- e.g. price at a new high shows no resistance. Reference Lines are CAPTURED at a moment, not recomputed every time you browse -- switching Chart type/Interval/Timeline only changes what the chart displays, it never changes your captured lines. Click "Regenerate" whenever you judge it\'s time (e.g. price already reached a line) to capture a fresh set based on whichever Timeline/Interval is currently selected. Drag any line to override it, click its × to remove it, or "+ Add Reference Line" to place a new one by hand. Cost/Sh (your real average cost) and Latest Price are shown separately as plain, non-draggable facts, not reference lines.':
        'วาด "Reference Lines" อัตโนมัติ -- ระดับ support/resistance ที่เลือกจาก swing high/low จริง (จุดที่ราคาเคยกลับตัว) โดยเลือกตามความใกล้กับราคาปัจจุบัน ไม่ใช่สูตรต้นทุนคงที่ สูงสุด 2 เส้นเหนือราคา (resistance สีแดง) และ 2 เส้นใต้ราคา (support สีเขียว) ฝั่งที่ไม่มีอะไรใกล้ๆ ก็ไม่แสดงเส้น เช่น ราคาทำจุดสูงสุดใหม่จะไม่มี resistance Reference Lines ถูกเก็บ ณ ช่วงเวลาหนึ่ง ไม่ได้คำนวณใหม่ทุกครั้งที่เปิดดู -- การเปลี่ยน Chart type/Interval/Timeline เปลี่ยนแค่สิ่งที่กราฟแสดง ไม่เปลี่ยนเส้นที่เก็บไว้ กด "Regenerate" เมื่อคุณเห็นว่าถึงเวลา (เช่น ราคาถึงเส้นแล้ว) เพื่อเก็บชุดใหม่ตาม Timeline/Interval ที่เลือกอยู่ ลากเส้นใดก็ได้เพื่อแก้ คลิก × เพื่อลบ หรือ "+ Add Reference Line" เพื่อวางเส้นใหม่เอง Cost/Sh (ต้นทุนเฉลี่ยจริงของคุณ) และ Latest Price แสดงแยกเป็นข้อเท็จจริงที่ลากไม่ได้ ไม่ใช่ reference line',
    'Or click "view" on a row in Monitor Stocks\' Reference Lines tab to jump straight here.':
        'หรือคลิก "view" ที่แถวในแท็บ Reference Lines ของ Monitor Stocks เพื่อมาที่นี่โดยตรง',
    "Couldn't fetch price history for {a}.":
        'ดึงประวัติราคาของ {a} ไม่ได้',
    "{a} isn't a current holding -- Reference Lines need a live position to anchor P/L to.":
        '{a} ไม่ใช่หุ้นที่ถืออยู่ -- Reference Lines ต้องมีสถานะจริงเพื่อใช้อ้างอิง P/L',
    'Capture a fresh set from the current Timeline/Interval, discarding any drags/deletes/manual adds.':
        'เก็บชุดใหม่จาก Timeline/Interval ปัจจุบัน และทิ้งการลาก/ลบ/เพิ่มเองทั้งหมด',
    '+ Add Reference Line':
        '+ เพิ่ม Reference Line',
    'Captured from {a} / {b} on {c}':
        'เก็บจาก {a} / {b} เมื่อ {c}',
    'Reference Lines vs. Cost/Sh':
        'Reference Lines เทียบกับ Cost/Sh',
    '= {a} of {b} shares':
        '= {a} จาก {b} หุ้น',
    '**Regenerate All Reference Lines**':
        '**Regenerate Reference Lines ทั้งหมด**',
    "Recaptures every held symbol's support/resistance from current price data. Paced to avoid yfinance rate limits (~1 symbol/sec) -- takes a minute or two for a full portfolio.":
        'เก็บ support/resistance ของทุก Symbol ที่ถืออยู่ใหม่จากข้อมูลราคาปัจจุบัน หน่วงเวลาเพื่อเลี่ยงขีดจำกัดของ yfinance (~1 Symbol/วินาที) -- พอร์ตเต็มใช้เวลาหนึ่งถึงสองนาที',
    '✅ Regenerated {a} of {b} symbols.':
        '✅ Regenerate แล้ว {a} จาก {b} Symbol',
    "This discards any manual drags, deletes, or added lines for **all {a}** currently-held symbols and replaces them with a fresh auto-detected set. This can't be undone in bulk -- you'd need to fix each symbol one at a time afterward.":
        'การทำนี้จะทิ้งการลาก ลบ หรือเพิ่มเส้นเองทั้งหมดของ Symbol ที่ถืออยู่ **ทั้ง {a} ตัว** และแทนที่ด้วยชุดที่ตรวจจับอัตโนมัติใหม่ ย้อนกลับทีเดียวทั้งหมดไม่ได้ -- ต้องไปแก้ทีละ Symbol ภายหลัง',
    'Cancel':
        'ยกเลิก',
    'Yes, regenerate all':
        'ใช่ Regenerate ทั้งหมด',
    'Regenerating... {a} / {b} -- {c}':
        'กำลัง Regenerate... {a} / {b} -- {c}',
    'No current holdings to analyze.':
        'ไม่มีหุ้นที่ถืออยู่ให้วิเคราะห์',
    '% to sell':
        '% ที่จะขาย',
    'No Reference Lines captured -- click "Regenerate" above, or "+ Add Reference Line" to place one by hand.':
        'ยังไม่มี Reference Lines ที่เก็บไว้ -- กด "Regenerate" ด้านบน หรือ "+ เพิ่ม Reference Line" เพื่อวางเอง',
    'Nearest reference line above: **${a}**  ·  below: **${b}**':
        'Reference line ที่ใกล้ที่สุดด้านบน: **${a}**  ·  ด้านล่าง: **${b}**',
    'Regenerate All ({a} symbols)':
        'Regenerate ทั้งหมด ({a} Symbol)',
    'Running...':
        'กำลังทำงาน...',
    '{a} rate-limited mid-run -- kept their previous lines untouched ({b}). You can regenerate just those individually from their own chart.':
        '{a} ติด rate limit กลางทาง -- เก็บเส้นเดิมไว้ไม่แตะต้อง ({b}) สามารถ Regenerate เฉพาะตัวเหล่านั้นทีละตัวได้จากกราฟของตัวเอง',
    'Nearest reference line above: **${a}**  ·  no captured line below current price.':
        'Reference line ที่ใกล้ที่สุดด้านบน: **${a}**  ·  ไม่มีเส้นที่เก็บไว้ใต้ราคาปัจจุบัน',
    'No captured line above current price  ·  nearest reference line below: **${a}**':
        'ไม่มีเส้นที่เก็บไว้เหนือราคาปัจจุบัน  ·  reference line ที่ใกล้ที่สุดด้านล่าง: **${a}**',
    "Confirms live-logged trades/dividends dated on or before **{a}** (the last officially processed statement) against the audited xlsx. Once confirmed, a row is marked reconciled here and won't be checked again.":
        'ยืนยันรายการซื้อขาย/ปันผลที่บันทึกสดซึ่งลงวันที่ ณ หรือก่อน **{a}** (statement ที่ประมวลผลอย่างเป็นทางการล่าสุด) เทียบกับ xlsx ที่ตรวจสอบแล้ว เมื่อยืนยัน แถวนั้นจะถูกทำเครื่องหมายว่า reconcile แล้วและจะไม่ตรวจซ้ำ',
    'Ready to confirm':
        'พร้อมยืนยัน',
    'Live-logged rows that were found in the xlsx exactly as entered.':
        'แถวที่บันทึกสดซึ่งพบใน xlsx ตรงตามที่กรอกทุกประการ',
    'Needs review':
        'ต้องตรวจสอบ',
    "Live-logged rows that don't match anything in the xlsx -- likely a data-entry mistake. No edit-in-place: fix by deleting the row and re-entering it correctly in Record Trade / Record Dividend, the same correction pattern used everywhere else in this app.":
        'แถวที่บันทึกสดซึ่งไม่ตรงกับอะไรใน xlsx เลย -- น่าจะกรอกผิด ไม่มีการแก้ในที่เดิม: แก้โดยลบแถวแล้วกรอกใหม่ให้ถูกที่ Record Trade / Record Dividend เช่นเดียวกับการแก้ไขที่อื่นในแอปนี้',
    'Official activity not yet logged':
        'รายการทางการที่ยังไม่ได้บันทึก',
    'xlsx rows with no SQLite counterpart at all -- activity that was never entered into this app. Fix by logging it fresh in Record Trade / Record Dividend.':
        'แถวใน xlsx ที่ไม่มีคู่ใน SQLite เลย -- รายการที่ไม่เคยกรอกเข้าแอปนี้ แก้โดยบันทึกใหม่ที่ Record Trade / Record Dividend',
    'Scan full history (all months, not just the newest statement)':
        'สแกนประวัติทั้งหมด (ทุกเดือน ไม่ใช่แค่ statement ล่าสุด)',
    'Nothing to confirm right now.':
        'ไม่มีอะไรให้ยืนยันตอนนี้',
    'Nothing flagged -- every candidate matched.':
        'ไม่มีอะไรถูกติดธง -- ทุกรายการตรงกัน',
    'No gaps found {a}.':
        'ไม่พบช่องว่าง {a}',
    'Mark all {a} as reconciled':
        'ทำเครื่องหมาย reconcile แล้วทั้ง {a} แถว',
    'Mark all {a} matched rows across {b} statement month(s) as reconciled?':
        'ทำเครื่องหมายว่า reconcile แล้วสำหรับ {a} แถวที่ตรงกันใน {b} เดือนของ statement?',
    'Yes, mark all as reconciled':
        'ใช่ ทำเครื่องหมาย reconcile ทั้งหมด',
    'Trades ({a})':
        'รายการซื้อขาย ({a})',
    'Dividends/Interest ({a})':
        'ปันผล/ดอกเบี้ย ({a})',
    '{a} -- {b} row(s)':
        '{a} -- {b} แถว',
    'Mark {a} row(s) in {b} as reconciled':
        'ทำเครื่องหมาย {a} แถวใน {b} ว่า reconcile แล้ว',
    "Classifies each symbol you've ever traded as Dividend or Growth, matching how you already track two separate portfolios. Others is the default for anything not yet sorted -- this is a one-time tag per symbol, not per trade, and you can change it here anytime.":
        'จัดประเภทแต่ละ Symbol ที่เคยซื้อขายเป็น Dividend หรือ Growth ตามที่คุณติดตามสองพอร์ตแยกกันอยู่แล้ว Others เป็นค่าเริ่มต้นสำหรับสิ่งที่ยังไม่ได้จัด -- เป็นป้ายครั้งเดียวต่อ Symbol ไม่ใช่ต่อรายการซื้อขาย และเปลี่ยนที่นี่เมื่อไรก็ได้',
    'Check the box next to several symbols and use a bulk-set button below -- faster than editing the dropdown one row at a time. Bulk actions apply immediately; the dropdown column still needs the Save button for one-off changes.':
        'ติ๊กช่องข้างหลาย Symbol แล้วใช้ปุ่มตั้งค่าแบบกลุ่มด้านล่าง -- เร็วกว่าแก้ dropdown ทีละแถว การตั้งแบบกลุ่มมีผลทันที ส่วนคอลัมน์ dropdown ยังต้องกดปุ่ม Save สำหรับการแก้ทีละรายการ',
    'Showing {a} of {b} symbols.':
        'แสดง {a} จาก {b} Symbol',
    'Save dropdown changes':
        'บันทึกการแก้ dropdown',
    'Set {a} symbol(s) to {b}.':
        'ตั้ง {a} Symbol เป็น {b} แล้ว',
    'Set {a} selected to Dividend':
        'ตั้ง {a} ที่เลือกเป็น Dividend',
    'Set {a} selected to Growth':
        'ตั้ง {a} ที่เลือกเป็น Growth',
    'Set {a} selected to Others':
        'ตั้ง {a} ที่เลือกเป็น Others',
    'Updated {a} symbol(s).':
        'อัปเดต {a} Symbol แล้ว',
    'No changes to save.':
        'ไม่มีอะไรให้บันทึก',
    'System Backup':
        'สำรองข้อมูลระบบ',
    "Manual, on-demand backups of your two most at-risk files -- the live database and the official Statement workbook. Click a button to take a timestamped, version-labeled copy into data/backups/ (not tracked in git). Filenames follow bk-<type>-<version>-[<date range>-]<ddmmyy>-<hhmm>, e.g. bk-portfolio-v2.3-290726-1430.db -- version is read from your current git branch automatically, never hand-typed, so it can't go stale. This is backup-only for now; restoring from a backup isn't built yet.":
        'สำรองข้อมูลด้วยตนเองตามต้องการสำหรับไฟล์เสี่ยงสูญหายที่สุดสองไฟล์ -- ฐานข้อมูลจริงและ workbook Statement ทางการ กดปุ่มเพื่อทำสำเนาที่ติดเวลาและเวอร์ชันลง data/backups/ (ไม่ถูก track ใน git) ชื่อไฟล์เป็นแบบ bk-<type>-<version>-[<date range>-]<ddmmyy>-<hhmm> เช่น bk-portfolio-v2.3-290726-1430.db -- เวอร์ชันอ่านจาก git branch ปัจจุบันอัตโนมัติ ไม่พิมพ์เอง จึงไม่ล้าสมัย ตอนนี้เป็นการสำรองอย่างเดียว ยังไม่มีการกู้คืนจากไฟล์สำรอง',
    'Current status':
        'สถานะปัจจุบัน',
    'Take a backup':
        'สำรองข้อมูล',
    'Backup history':
        'ประวัติการสำรอง',
    '**Database**':
        '**ฐานข้อมูล**',
    '**Official Statement**':
        '**Statement ทางการ**',
    'Last backup: none taken yet.':
        'สำรองล่าสุด: ยังไม่เคยสำรอง',
    'Last backup: {a} ({b})':
        'สำรองล่าสุด: {a} ({b})',
    'Note (optional)':
        'หมายเหตุ (ไม่บังคับ)',
    'Saved alongside this backup, shown in the history table below.':
        'บันทึกไว้กับไฟล์สำรองนี้ และแสดงในตารางประวัติด้านล่าง',
    'Backup Database Now':
        'สำรองฐานข้อมูลตอนนี้',
    "Uses SQLite's own backup API, not a plain file copy -- guarantees a consistent snapshot even while the app has the database open, unlike a raw copy which can grab a torn, mid-write read.":
        'ใช้ backup API ของ SQLite เอง ไม่ใช่การคัดลอกไฟล์ธรรมดา -- รับประกัน snapshot ที่สอดคล้องกันแม้แอปเปิดฐานข้อมูลอยู่ ต่างจากการคัดลอกดิบที่อาจได้ข้อมูลที่เขียนค้างครึ่งๆ',
    'Backup Official Statement Now':
        'สำรอง Statement ทางการตอนนี้',
    "Matched by filename pattern (Offshore_Statements_*.xlsx), not a fixed name -- keeps working after this file is renamed for a new month's date range.":
        'จับคู่ด้วยรูปแบบชื่อไฟล์ (Offshore_Statements_*.xlsx) ไม่ใช่ชื่อตายตัว -- ยังใช้ได้หลังเปลี่ยนชื่อไฟล์ตามช่วงวันที่ของเดือนใหม่',
    'No backups taken yet.':
        'ยังไม่มีไฟล์สำรอง',
    'Showing {a} of {b} backups.':
        'แสดง {a} จาก {b} ไฟล์สำรอง',
    'Size: {a} bytes':
        'ขนาด: {a} ไบต์',
    'Last modified: {a}':
        'แก้ไขล่าสุด: {a}',
    'Not found.':
        'ไม่พบ',
    'File: {a}':
        'ไฟล์: {a}',
    'No {a} backups yet.':
        'ยังไม่มีไฟล์สำรอง {a}',
    "{a} matching files found -- ambiguous, can't back up until only one remains.":
        'พบไฟล์ที่ตรงกัน {a} ไฟล์ -- กำกวม สำรองไม่ได้จนกว่าจะเหลือไฟล์เดียว',
    'Saved as {a}':
        'บันทึกเป็น {a}',
    'Backup failed: {a}':
        'สำรองไม่สำเร็จ: {a}',
    'Delete':
        'ลบ',
    "Delete {a}? This can't be undone.":
        'ลบ {a}? ย้อนกลับไม่ได้',
    'Yes, delete':
        'ใช่ ลบเลย',
    'Log out':
        'ออกจากระบบ',
    'Version {a}':
        'เวอร์ชัน {a}',
    'Password':
        'รหัสผ่าน',
    'Log in':
        'เข้าสู่ระบบ',
    'Incorrect password.':
        'รหัสผ่านไม่ถูกต้อง',
    'Unrecognized device -- use your password below.':
        'ไม่รู้จักอุปกรณ์นี้ -- ใช้รหัสผ่านด้านล่าง',
    'Biometric login unavailable or cancelled -- use your password below.':
        'ล็อกอินด้วยชีวมิติไม่ได้หรือถูกยกเลิก -- ใช้รหัสผ่านด้านล่าง',
    'Biometric login failed to verify -- use your password below.':
        'ยืนยันการล็อกอินด้วยชีวมิติไม่สำเร็จ -- ใช้รหัสผ่านด้านล่าง',

    # ---- built-in-code captions
    '{a}: sector targets at **{b} / 100%**': '{a}: เป้าหมาย sector รวม **{b} / 100%**',
    '{a}: stock targets at **{b} / 100%**': '{a}: เป้าหมาย stock รวม **{b} / 100%**',
    'Nothing to show for this filter yet.': 'ยังไม่มีอะไรให้แสดงสำหรับตัวกรองนี้',
    '{a} contract(s) = {b} shares': '{a} สัญญา = {b} หุ้น',
    '1 contract = 100 shares': '1 สัญญา = 100 หุ้น',
    '**Buy progress:** bought {a} of {b} symbols  ·  {c} of {d} planned': '**ความคืบหน้าการซื้อ:** ซื้อแล้ว {a} จาก {b} Symbol  ·  {c} จากแผน {d}',
    'Data as of: {a}': 'ข้อมูล ณ: {a}',
}
