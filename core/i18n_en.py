"""V5.3 -- English text for the Tax pages, which were written in Thai first.
Key = the Thai text exactly as the page/core produces it; value = English. A key with
{name} placeholders matches a finished sentence (see core/i18n.from_thai); a placeholder
named be* holds a Buddhist-era year and is shown as A.D. Used only when the language is English."""

EN_TEXT: dict = {
    'ภาพรวมเงินทุกก้อนในบัญชีต่างประเทศ: เงินต้น · กำไร/ปันผลที่ยังไม่โอนกลับ · โอนกลับไทยแล้ว · ใช้ผ่านบัตร Dime! Nern — ตัวเลขเป็น USD':
        'Overview of every pool of money in the overseas account: principal · profit/dividends not yet remitted · remitted to Thailand · spent on the Dime! Nern card — amounts in USD',
    'ปีภาษี':
        'Tax year',
    'เงินต้นคงเหลือ (มีหลักฐาน)':
        'Principal remaining (with evidence)',
    'โอนกลับได้โดยไม่เสียภาษี · ยังไม่มีหลักฐานอีก {a} (รอตรวจสอบ)':
        'Can be remitted tax-free · another {a} still has no evidence (to review)',
    'กำไร/ปันผล ยังไม่โอนกลับ':
        'Profit/dividends not yet remitted',
    'เกิดตั้งแต่ 2567 → ต้องยื่นเมื่อโอนเข้าไทย':
        'Arose from 2024 (B.E. 2567) → must be declared when brought into Thailand',
    'ได้รับยกเว้น (เกิดก่อน 2567)':
        'Exempt (arose before 2024)',
    'กำไร/ปันผลก่อนปี 2567 ที่ยังเหลือ':
        'Profit/dividends from before 2024 still remaining',
    'โอนกลับไทยแล้ว':
        'Remitted to Thailand',
    'ใช้ผ่านบัตร Dime! Nern':
        'Spent on the Dime! Nern card',
    'ใช้ในต่างประเทศ — ยังไม่เปิดสวิตช์ภาษี':
        'Spent abroad — tax not triggered',
    'ภาษีถูกหัก ณ ที่จ่าย US (WHT)':
        'US withholding tax (WHT)',
    'ส่วนของปันผลที่โอนกลับแล้ว (ใช้เป็นเครดิตภาษี DTA ได้) {a}':
        'Part of the dividends already remitted (usable as a DTA tax credit) {a}',
    'เงินคงเหลือในต่างประเทศ แยกตามสถานะภาษี':
        'Money remaining overseas, by tax status',
    'ขาดทุนรวม {a} ไม่นำมาหักลบกับกำไร (คิดภาษีรายรายการ) — เงินจริงในบัญชีจึงน้อยกว่าผลรวมของก้อนเงิน':
        'Total losses {a} are not offset against profit (taxed per transaction) — so real cash in the account is lower than the sum of the pools',
    'ไม่นับรายการหุ้นไทยและกองทุนรวมใน Dime เพราะไม่ใช่เงินได้จากต่างประเทศ':
        'Thai stocks and mutual funds in Dime are not counted because they are not foreign-sourced income',
    'ต้น {a} · ยกเว้น {b} · ต้องยื่น {c}':
        'Principal {a} · exempt {b} · to declare {c}',
    'รอตรวจสอบ {a} รายการ — เงินเข้า/ออกที่ยังจับคู่ไม่ได้ ยังไม่นับเป็นเงินต้น':
        '{a} items to review — deposits/withdrawals not matched yet; not counted as principal',
    'ดูรายการรอตรวจสอบ →':
        'See items to review →',
    'กำไร/ปันผล แยกตาม Port':
        'Profit/dividends by port',
    'เงินออกล่าสุด':
        'Latest money out',
    'ดูทั้งหมด / บันทึกเงินออก →':
        'See all / record money out →',
    ' · ยังไม่มีหลักฐาน {a}':
        ' · no evidence yet {a}',
    'เงินต้น':
        'Principal',
    'เงินต้นรอหลักฐาน':
        'Principal awaiting evidence',
    'ต้องยื่นเมื่อโอน':
        'To declare when remitted',
    'ยกเว้น':
        'Exempt',
    'ยังไม่มีการบันทึกเงินออก':
        'No money out recorded yet',
    'ทั้งหมด':
        'All',
    'ทุก Port':
        'All ports',
    'เกิดขึ้นทั้งหมด':
        'Total arisen',
    'ใช้/โอนแล้ว':
        'Used / remitted',
    'คงเหลือ':
        'Remaining',
    'วันที่':
        'Date',
    'ประเภท':
        'Type',
    'ตัดจาก':
        'Taken from',
    'Money Out — บันทึกเงินออก':
        'Money Out — record money out',
    'บันทึกทุกครั้งที่โอนเงินกลับธนาคารไทยหรือรูดบัตร Dime! Nern แล้วเลือกว่าตัดจากก้อนเงินไหน ก้อนที่ตัดแล้วจะถูกหักยอดคงเหลือ จึงไม่ถูกนับซ้ำ':
        'Record every transfer back to a Thai bank or Dime! Nern card spend, then pick which pool it is taken from. A pool that has been taken from has its balance reduced, so it is never counted twice.',
    'ยอดเงิน (USD)':
        'Amount (USD)',
    'เรท BOT (฿/$)':
        'BOT rate (฿/$)',
    'ดึงอัตโนมัติ: {a} · แก้ได้ (ข้อมูล ธปท. ผ่าน Frankfurter — ชั่วคราว)':
        'Fetched automatically: {a} · editable (Bank of Thailand data via Frankfurter — temporary)',
    'เทียบเป็นเงินบาท':
        'Equivalent in baht',
    'ที่อยู่ไฟล์หลักฐานใน Dropbox (ใต้ Dropbox/Dime (Tax)/)':
        'Evidence file path in Dropbox (under Dropbox/Dime (Tax)/)',
    'ลิงก์ Dropbox (คัดลอกไปเปิดใน Browser ได้เลย — ถ้ายังไม่ได้วางไฟล์ Dropbox จะแจ้งว่าไม่พบ)':
        'Dropbox link (copy it into a browser — says not found if the file has not been placed in Dropbox yet)',
    'ตัดยอดจากก้อนเงินไหน':
        'Which pool is it taken from',
    'กติกาการตัดยอด':
        'Allocation rule',
    'ยอดตัดรวม / ยอดเงินออก (USD)':
        'Total allocated / money out (USD)',
    'ไม่ต้องยื่น':
        'Not declared',
    'บันทึกเงินออก':
        'Save money out',
    'ล้างฟอร์ม':
        'Clear form',
    'ประวัติเงินออก':
        'Money out history',
    'รูดบัตร Nern = ใช้เงินในต่างประเทศ ไม่ได้นำเงินเข้าไทย → ยังไม่เปิดสวิตช์ภาษี แต่ระบบจะบันทึกว่าก้อนไหนถูกใช้ไป เพื่อไม่ให้นับซ้ำและย้อนดูได้ภายหลัง':
        'Nern card spend = spending abroad, no money brought into Thailand → tax not triggered yet, but the app records which pool was used so it is not counted twice and can be traced later',
    '฿{a}':
        '฿{a}',
    'เงินเข้าบัญชีไหน':
        'Which account receives the money',
    'ผูกกับรายการถอนจาก Alpaca (STKSWO)':
        'Link to the Alpaca withdrawal (STKSWO)',
    'ร้านค้า / หมายเหตุ':
        'Merchant / note',
    'บัญชีปลายทางในไทย (ไม่บังคับ) / หมายเหตุ':
        'Destination account in Thailand (optional) / note',
    'ก้อนเงิน':
        'Pool',
    'ตัดยอด (USD)':
        'Amount taken (USD)',
    'เหตุผลที่เลือกเอง (บันทึกไว้เป็นหลักฐาน)':
        'Reason for choosing manually (kept as evidence)',
    'ใส่ยอดเงิน':
        'Enter an amount',
    'กำไร/ปันผลที่ใช้ (ยังไม่ต้องยื่น)':
        'Profit/dividends used (not declared yet)',
    'ต้องยื่น (กำไร/ปันผล ตั้งแต่ 2567)':
        'To declare (profit/dividends from 2024)',
    'มีเงินต้นที่ยังไม่มีหลักฐาน {a} — สรรพากรอาจถือเป็นเงินได้ ถ้าพิสูจน์ไม่ได้ ควรหาหลักฐานก่อนยื่น':
        'There is {a} of principal with no evidence yet — the Revenue Department may treat it as income if it cannot be proven; find evidence before filing',
    'ปีภาษี {a} ยื่นแล้ว — บันทึกเพิ่มไม่ได้':
        'Tax year {a} is filed — nothing more can be recorded',
    'บันทึกแล้ว (#{a}) — ตัดยอด {b} ก้อน':
        'Saved (#{a}) — allocated from {b} pools',
    'ก้อนที่ระบบเสนอได้ไม่พอ ขาดอีก {a} — เพิ่มก้อนเอง (เช่น เงินต้นที่ยังรอหลักฐาน) หรือแก้ยอด':
        'The suggested pools are not enough, short by {a} — add pools manually (e.g. principal awaiting evidence) or change the amount',
    '≈ ฿{a} ต้องรวมยื่น ภ.ง.ด.90':
        '≈ ฿{a} to include in ภ.ง.ด.90',
    '฿0.00 — ไม่มีเงินได้ต้องยื่น':
        '฿0.00 — no income to declare',
    'เรท':
        'Rate',
    'บาท':
        'THB',
    'ไม่พบเรท':
        'Rate not found',
    'บันทึกไม่ได้: ':
        'Cannot save: ',
    'ล็อก (ยื่นแล้ว)':
        'Locked (filed)',
    'โอนกลับธนาคารไทย':
        'Transfer back to a Thai bank',
    'รูดบัตร Dime! Nern':
        'Dime! Nern card spend',
    'เงินต้นก่อน (ระบบแนะนำ)':
        'Principal first (suggested)',
    'กำไรเก่าสุดก่อน':
        'Oldest profit first',
    'เลือกเอง':
        'Choose manually',
    'ลบ':
        'Delete',
    'ลบเงินออก #{a} ยอด {b}? ยอดจะคืนให้ก้อนเงินที่ตัดไป':
        'Delete money out #{a} of {b}? The amount returns to the pools it was taken from',
    'ยืนยันลบ':
        'Confirm delete',
    'อื่นๆ':
        'Other',
    '— ไม่ผูก —':
        '— not linked —',
    'เหตุผล: {a}':
        'Reason: {a}',
    'เงินเข้า Alpaca (STKSWI)':
        'Deposit into Alpaca (STKSWI)',
    'ถอนออกจาก Alpaca (STKSWO)':
        'Withdrawal from Alpaca (STKSWO)',
    'เงินออกจาก Save ••3094':
        'Money out of Save ••3094',
    'เงินเข้า FCD ••3493':
        'Money into FCD ••3493',
    'เงินออกจาก FCD ••3493':
        'Money out of FCD ••3493',
    'เป็นเงินต้น (แนบหลักฐาน)':
        'Is principal (evidence attached)',
    'ไม่เกี่ยวกับหุ้น':
        'Not related to stocks',
    'รอเอกสารเพิ่ม':
        'Awaiting more documents',
    'Source Ledger — ก้อนเงิน':
        'Source Ledger — money pools',
    'เงินทุกก้อนในบัญชี สร้างจาก transaction เดิมโดยอัตโนมัติ (เงินฝาก, การขายแบบ FIFO, ปันผล, option, ดอกเบี้ย) เลือกแถวเพื่อย้อนรอยว่าก้อนนี้มาจากไหน และถูกใช้ไปกับเงินออกครั้งไหน':
        'Every pool of money in the account, built automatically from existing transactions (deposits, FIFO sales, dividends, options, interest). Select a row to trace where the pool came from and which money outs used it.',
    'รอตรวจสอบ ({a})':
        'To review ({a})',
    'ดอกเบี้ย (Cash)':
        'Interest (Cash)',
    'เงินต้นรอหลักฐาน ({a})':
        'Principal awaiting evidence ({a})',
    'กรอง':
        'Filter',
    'ปีที่เกิด':
        'Year arisen',
    'สถานะภาษี':
        'Tax status',
    'รวมกลุ่มตามเดือน':
        'Group by month',
    'จำนวนก้อน':
        'Number of pools',
    'ยอดตั้งต้นรวม (ไม่รวมขาดทุน)':
        'Total original amount (excl. losses)',
    'คงเหลือรวม':
        'Total remaining',
    'ขาดทุนรวม (ไม่หักลบ)':
        'Total losses (not offset)',
    'เงินเข้า/ออกที่ระบบจับคู่ไม่ได้ ระบบไม่เดา — ตรวจแล้วระบุเอง ส่วนใหญ่เกิดจาก statement ธนาคารเดือนนั้นยังไม่มี':
        'Deposits/withdrawals the app could not match. It does not guess — check and resolve them yourself. Usually the bank statement for that month is missing.',
    'แสดงรายการที่ตัดสินแล้วด้วย':
        'Also show resolved items',
    'ยอดตั้งต้น':
        'Original',
    'ใช้แล้ว':
        'Used',
    'เงินต้นจริงเป็นการโอนเล็กๆ หลายครั้ง — รวมเป็นแถวต่อเดือนเพื่อให้อ่านง่าย':
        'Real principal arrives as many small transfers — grouped into one row per month for readability',
    'ปิด "รวมกลุ่มตามเดือน" เพื่อเลือกดูรายก้อนและย้อนรอย':
        'Turn off "Group by month" to pick a single pool and trace it',
    'การขายที่ขาดทุนไม่สร้างก้อนกำไร และไม่นำไปหักลบกับรายการอื่น ตามหลักคิดภาษีรายรายการ':
        'A losing sale creates no profit pool and is not offset against anything else, following per-transaction tax logic',
    'ไม่มีรายการรอตรวจสอบ':
        'Nothing to review',
    'ย้อนรอยก้อนเงิน {a}':
        'Trace of pool {a}',
    '{a} &nbsp; {b} {c} · เกิด {d} · Port {e}':
        '{a} &nbsp; {b} {c} · arose {d} · Port {e}',
    'ยอดตั้งต้น {a} · ใช้แล้ว {b} · คงเหลือ {c}':
        'Original {a} · used {b} · remaining {c}',
    '**ถูกใช้ไปกับเงินออก**':
        '**Used by these money outs**',
    'ปันผล gross {a} − WHT {b}':
        'Dividend gross {a} − WHT {b}',
    'ยังไม่ถูกใช้ — ยังอยู่ในบัญชีต่างประเทศทั้งก้อน':
        'Not used yet — the whole pool is still in the overseas account',
    'statement ธนาคารที่มีรายการนี้':
        'Bank statement containing this item',
    'หลักฐานที่ระบุไว้':
        'Evidence given',
    'ระบุเองเมื่อตรวจแล้ว':
        'Resolve it yourself once checked',
    'หมายเหตุ':
        'Note',
    'ที่อยู่ไฟล์หลักฐานใน Dropbox':
        'Evidence file path in Dropbox',
    'บันทึกผลตรวจ':
        'Save resolution',
    'ล้างผลตรวจ (กลับเป็นยังไม่ระบุ)':
        'Clear resolution (back to unresolved)',
    'ทุกปี':
        'All years',
    '**เส้นทางเงินต้น**':
        '**Principal route**',
    'ยังจับคู่ไม่ได้ — ไม่พบรายการธนาคารที่ตรงกัน (มักเพราะยังไม่มี statement เดือนนั้น) ระบุเองได้ที่แท็บ "รอตรวจสอบ"':
        'Not matched yet — no matching bank entry found (usually the statement for that month is missing). Resolve it yourself in the "To review" tab',
    'หลักฐานเงินออก #{a}':
        'Money out evidence #{a}',
    'เดือน':
        'Month',
    'ก้อน':
        'Pools',
    'วันที่เกิด':
        'Date arisen',
    'ที่มา (transaction)':
        'Origin (transaction)',
    'ที่มา: ':
        'Origin: ',
    'หลักฐาน {a} ({b})':
        'Evidence {a} ({b})',
    'ยังไม่ระบุ':
        'Unresolved',
    'รายการ':
        'Item',
    'ยอด':
        'Amount',
    'ผลตรวจ':
        'Result',
    'ตัดไป':
        'Taken',
    'เงินออก #':
        'Money out #',
    'Tax Year — ยื่นภาษีรายปี':
        'Tax Year — yearly tax filing',
    'ห้องทำงานรายปี: ระบบดึงเงินที่ออกจาก Alpaca ในปีนั้นมาให้ เลือกรายการที่จะยื่น เช็กเอกสาร ประมาณภาษี แล้ว export ไปกรอก ภ.ง.ด.90':
        'Yearly workspace: the app pulls the money that left Alpaca in that year, you choose the items to declare, check documents, estimate the tax, then export it to fill in ภ.ง.ด.90',
    'ปีภาษี {be} ({ad})':
        'Tax year {ad}',
    'ปี {be} ยังไม่มีเงินออกจาก Alpaca → ยังไม่มีเงินได้ต่างประเทศต้องยื่น (Checklist จะแสดงเมื่อมีการโอน)':
        'Year {be} has no money out of Alpaca → no foreign income to declare yet (the Checklist appears once a transfer happens)',
    'ไปเคลียร์รายการรอตรวจสอบ → Source Ledger':
        'Go clear the items to review → Source Ledger',
    '1 เลือกรายการ':
        '1 Select items',
    '2 Checklist เอกสาร ({a}/{b})':
        '2 Document checklist ({a}/{b})',
    '3 ประมาณภาษี':
        '3 Tax estimate',
    '4 จำลองก่อนโอน':
        '4 Simulate a transfer',
    '5 Export & ยื่นแล้ว':
        '5 Export & mark filed',
    '6 เอกสารที่ขาด ({a})':
        '6 Missing documents ({a})',
    'ประมาณภาษีจากเงินได้ต่างประเทศ **฿{a}** ตามอัตราภาษีขั้นสูงสุดที่คุณอยู่ (ขึ้นกับรายได้อื่นทั้งปี)':
        'Tax estimated on foreign income of **฿{a}** at your top tax bracket (depends on your other income for the year)',
    'อัตราภาษีขั้นสูงสุด':
        'Top tax bracket',
    'ภาษีไทยก่อนหักเครดิต':
        'Thai tax before credit',
    'หักเครดิตภาษี US (DTA)':
        'Less US tax credit (DTA)',
    '− ฿{a}':
        '− ฿{a}',
    'ประมาณภาษีที่ต้องจ่ายเพิ่ม':
        'Estimated extra tax to pay',
    '≈ ฿{a}':
        '≈ ฿{a}',
    'เป็นการประมาณแบบใช้อัตราขั้นสูงสุดคูณเงินได้ ไม่ใช่การคำนวณภาษีทั้งปี — เครดิตภาษีหักได้ไม่เกินภาษีไทยของเงินปันผลก้อนนั้น · Option/เครดิต ยังรอยืนยันประเภทเงินได้':
        'An estimate using the top bracket × income, not a full-year tax computation — the credit cannot exceed the Thai tax on that dividend · Option/credit income types are still to be confirmed',
    'อยากโอนกลับ (USD)':
        'Amount to transfer back (USD)',
    'จำลองเท่านั้น ยังไม่บันทึกอะไร — โอนจริงแล้วไปบันทึกที่หน้า Money Out':
        'Simulation only, nothing is saved — after a real transfer, record it on the Money Out page',
    'ไปหน้า Money Out →':
        'Go to Money Out →',
    'ดาวน์โหลด Excel สรุปรายการ + รายการเอกสาร':
        'Download Excel: items summary + document list',
    'ไฟล์ Excel มี 5 ชีต: สรุป · ช่อง ภ.ง.ด.90 · รายการทุกก้อน · รายการเอกสาร (พร้อมที่อยู่ไฟล์) · คำขอเอกสาร':
        'The Excel file has 5 sheets: summary · ภ.ง.ด.90 lines · every pool · document list (with file paths) · document requests',
    'เอกสารที่ยังขาด และการขอเอกสาร — เปลี่ยนสถานะได้ในตาราง (ยังไม่ขอ → ขอแล้ว → ได้รับแล้ว)':
        'Missing documents and document requests — change the status in the table (not requested → requested → received)',
    'อีเมล':
        'Email',
    'โทร':
        'Phone',
    'สาขา':
        'Branch',
    'แอป':
        'App',
    'บันทึกตารางคำขอ':
        'Save request table',
    'ได้รับแล้ว → เก็บไฟล์ใน Dropbox แล้วใส่ที่อยู่ไฟล์ในแท็บ 2 Checklist':
        'Received → keep the file in Dropbox and put its path in tab 2 Checklist',
    '**แจ้งเตือน ({a})**  \n':
        '**Alerts ({a})**  \n',
    'ไม่มีเงินออกในปีนี้':
        'No money out in this year',
    'เงินได้ต่างประเทศที่ต้องยื่น':
        'Foreign income to declare',
    'เครดิตภาษีต่างประเทศ (DTA)':
        'Foreign tax credit (DTA)',
    'เงินออกทั้งปี (USD)':
        'Money out for the year (USD)',
    '○ ยังไม่เกิด — ไม่มีเงินออกในปีนี้ จึงยังไม่มีเอกสารที่ต้องใช้':
        '○ Not applicable — no money out this year, so no documents are needed',
    'พร้อมแล้ว **{a}** จาก {b} รายการ · ที่อยู่ไฟล์อยู่ใต้ `Dropbox/Dime (Tax)/` — กดลิงก์เพื่อเปิดใน Dropbox':
        'Ready **{a}** of {b} items · file paths are under `Dropbox/Dime (Tax)/` — click the link to open in Dropbox',
    'สถานะเริ่มต้นมาจากข้อมูลในระบบ (เช่น statement ที่นำเข้าแล้ว = มีแล้ว) — แก้ได้ทุกช่อง':
        'The starting status comes from data already in the app (e.g. an imported statement = have it) — every cell is editable',
    'เรท BOT':
        'BOT rate',
    'ล่าสุด: {a}':
        'Latest: {a}',
    'ยังเหลือเงินต้นที่มีหลักฐานให้โอนได้โดยไม่ต้องยื่นอีก **{a}** — เงินต้นที่ยังรอหลักฐานไม่นับรวม':
        'There is still principal with evidence that can be transferred without declaring: **{a}** — principal awaiting evidence is not counted',
    'ยื่นแล้ว {a} — เงินออกของปีนี้ถูกล็อก (แก้/ลบไม่ได้) · สรรพากรตรวจย้อนหลังได้ถึง {b} เก็บเอกสารไว้จนถึงวันนั้น':
        "Filed {a} — this year's money outs are locked (cannot edit/delete) · the Revenue Department can audit back to {b}; keep the documents until then",
    'ยกเลิกสถานะยื่นแล้ว':
        'Cancel filed status',
    'วันที่ยื่นแบบ':
        'Filing date',
    'Mark ว่ายื่นแล้ว':
        'Mark as filed',
    'กดหลังยื่น ภ.ง.ด.90 จริง — ระบบจะล็อกเงินออกของปีนี้ และเริ่มนับอายุความ 5 ปี':
        "Press after actually filing ภ.ง.ด.90 — the app locks this year's money outs and starts the 5-year limitation clock",
    '**ระบบเดาว่าน่าจะขาด** (จากรายการเงินเข้า/ออกที่ยังจับคู่ไม่ได้)':
        '**The app guesses these are missing** (from deposits/withdrawals not matched yet)',
    'เพิ่มทั้งหมดเป็นคำขอ (สถานะ: ยังไม่ขอ)':
        'Add all as requests (status: not requested)',
    ' — ระบบแยกให้ว่าส่วนไหนต้องยื่น':
        ' — the app splits out which parts must be declared',
    'ทุกก้อนที่ออกในปีนี้ไม่ต้องยื่น (เงินต้น / เกิดก่อน 2567 / คืนทุน / คืนภาษี)':
        'Nothing from this year needs declaring (principal / arose before 2024 / return of capital / tax refund)',
    '**ก้อนที่ต้องยื่น** — ติ๊กออกได้ถ้ามีเหตุผล (เช่น ยืนยันกับสรรพากรแล้วว่าไม่ต้องยื่น)':
        '**Pools to declare** — untick one if there is a reason (e.g. confirmed with the Revenue Department that it need not be declared)',
    '☑ รวมยื่นทั้งหมด':
        '☑ Include all',
    '☐ ไม่รวมทั้งหมด':
        '☐ Exclude all',
    'ติ๊ก/ยกเลิกได้หลายช่อง ยอดที่เลือกอัปเดตทันที แล้วกด "บันทึกการเลือก" ครั้งเดียว':
        'Tick/untick several cells; the selected total updates immediately, then press "Save selection" once',
    'หักภาษีที่ US คืนมาแล้ว ฿{a}':
        'Less US tax already refunded ฿{a}',
    'ติ๊กออก {a}':
        'Unticked {a}',
    '✓ มีแล้ว':
        '✓ Have it',
    '☐ ขาด':
        '☐ Missing',
    '– ไม่บังคับ':
        '– Optional',
    'จำกัดที่ภาษีไทยของปันผล ({a} × ฿{b})':
        'Capped at the Thai tax on dividends ({a} × ฿{b})',
    'ใช้ WHT ได้เต็ม':
        'WHT used in full',
    ' · WHT ฿{a} หักส่วนที่ US คืนมาแล้ว ฿{b}':
        ' · WHT ฿{a} less the part the US refunded ฿{b}',
    'เอกสาร':
        'Document',
    'ช่วงที่ขาด':
        'Missing period',
    'ใช้เป็นหลักฐาน':
        'Used as evidence for',
    'ขอจาก':
        'Request from',
    'ช่องทาง':
        'Channel',
    'วันที่ขอ':
        'Requested on',
    'สถานะ':
        'Status',
    'ที่อยู่ไฟล์':
        'File path',
    'เงินออกในปีนี้: ':
        'Money out this year: ',
    'บันทึกการเลือก':
        'Save selection',
    'ก้อนที่ไม่ต้องยื่น ({a} ก้อน · {b})':
        'Pools not to declare ({a} pools · {b})',
    'รวมยื่น':
        'Include',
    'เงินออก':
        'Money out',
    'ประเภทเงินได้':
        'Income type',
    'WHT (บาท)':
        'WHT (THB)',
    '**ที่เลือกอยู่: {a} จาก {b} ก้อน · ฿{c} (US\\${d})**':
        '**Selected: {a} of {b} pools · ฿{c} (US\\${d})**',
    'รายละเอียด':
        'Details',
    'เปิด':
        'Open',
    'กติกาตัดยอด':
        'Allocation rule',
    'ต้องยื่น (บาท)':
        'To declare (THB)',
    'ภาษีประมาณ (บาท)':
        'Estimated tax (THB)',
    'ช่องใน ภ.ง.ด.90':
        'PND.90 line',
    'ยังไม่มียอด gross — ใช้ยอดสุทธิ':
        'No gross amount yet — using the net amount',
    ' — ⚠ ยังไม่ได้บันทึก':
        ' — ⚠ not saved yet',
    'รายการที่ติด':
        'Items stuck',
    'วันที่เงินออก':
        'Money out date',
    'ใต้ Dropbox/Dime (Tax)/ เช่น 6-Dividend/1042-S_2025.pdf':
        'Under Dropbox/Dime (Tax)/ e.g. 6-Dividend/1042-S_2025.pdf',
    'เหตุผล':
        'Reason',
    'ขาด':
        'Short',
    'เครื่องมือช่วยจัดเตรียมข้อมูล ไม่ใช่คำแนะนำภาษี — ควรให้ผู้เชี่ยวชาญตรวจก่อนยื่นจริง':
        'A tool to help prepare data, not tax advice — have a professional review before actually filing',
    '[เปิดใน Dropbox ↗]({a})':
        '[Open in Dropbox ↗]({a})',
    'รอตรวจสอบ':
        'To review',
    'ไม่ต้องยื่น (ก่อน 2567 / คืนทุน / คืนภาษี)':
        'Not declared (before 2024 / return of capital / tax refund)',
    'ขาดทุน (ไม่หักลบ)':
        'Loss (not offset)',
    'กำไรขายหุ้น':
        'Stock sale gain',
    'ขาดทุนขายหุ้น':
        'Stock sale loss',
    'ปันผล':
        'Dividend',
    'ดอกเบี้ย':
        'Interest',
    'กำไร Option':
        'Option gain',
    'ขาดทุน Option':
        'Option loss',
    'คืนภาษีหัก ณ ที่จ่าย':
        'Withholding tax refund',
    'เครดิต':
        'Credit',
    'คืนทุน (Capital Distribution)':
        'Return of capital (Capital Distribution)',
    'โอนกลับไทย':
        'Transfer to Thailand',
    'บัตร Nern':
        'Nern card',
    'เงินเข้าบัญชีหุ้น':
        'Money into the stock account',
    'ดอกเบี้ยเงินสด':
        'Cash interest',
    '−฿{a}':
        '−฿{a}',
    'โอนออกจากไทย · เรทจริง {a} ฿/$':
        'Transferred out of Thailand · actual rate {a} ฿/$',
    'โอนออกไป Dime':
        'Transferred out to Dime',
    'รวม':
        'Total',
    'โอนเข้า FCD · เรทจริง {a} ฿/$':
        'Transferred into FCD · actual rate {a} ฿/$',
    'เงินต้น -- ไม่ต้องยื่น':
        'Principal -- not declared',
    'ยกเว้น -- เกิดก่อน 2567':
        'Exempt -- arose before 2024',
    'คืนภาษี US -- ลดเครดิตภาษีแทน':
        'US tax refund -- reduces the tax credit instead',
    'คืนทุน -- ไม่ใช่เงินได้':
        'Return of capital -- not income',
    'ยังไม่ขอ':
        'Not requested',
    'ขอแล้ว · รอคำตอบ':
        'Requested · awaiting reply',
    'ได้รับแล้ว ✓':
        'Received ✓',
    'ยื่นแล้ว ✓':
        'Filed ✓',
    'ยังไม่เกิด (ไม่มีเงินโอนกลับไทย)':
        'Not applicable yet (no money transferred to Thailand)',
    'มีเงินออก แต่ไม่มีเงินได้ต้องยื่น':
        'Money out but no income to declare',
    'กำลังเตรียม':
        'Preparing',
    'เงินออก / โอนกลับไทย':
        'Money out / transfer to Thailand',
    'เงินต้น -- เส้นทาง Save → FCD → Alpaca':
        'Principal -- route Save → FCD → Alpaca',
    'Statement รายเดือน Dime/Alpaca':
        'Monthly Dime/Alpaca statements',
    'กำไรขายหุ้น / Option':
        'Stock / Option gains',
    'เงินปันผล':
        'Dividends',
    '40(4)(ช)':
        '40(4)(ช)',
    'ผลประโยชน์จากการโอนหุ้น (กำไรขายหุ้นต่างประเทศ)':
        'Benefit from transferring shares (foreign stock gains)',
    '40(4)(ข)':
        '40(4)(ข)',
    'เงินปันผลต่างประเทศ (ยอดก่อนหักภาษี)':
        'Foreign dividends (before tax)',
    '40(4)(ก)':
        '40(4)(ก)',
    'ดอกเบี้ยต่างประเทศ':
        'Foreign interest',
    'กำไร Option (รอยืนยันประเภทเงินได้)':
        'Option gain (income type to be confirmed)',
    'เงินได้อื่น -- เครดิต (รอยืนยันประเภทเงินได้)':
        'Other income -- credit (income type to be confirmed)',
    'เรท BOT ของทุกรายการ':
        'BOT rate for every item',
    'เงินต้น (บาทออกจากไทย)':
        'Principal (baht leaving Thailand)',
    'เงินต้น (USD เข้า FCD)':
        'Principal (USD into FCD)',
    'เงินต้น (USD ออกไป Dime)':
        'Principal (USD out to Dime)',
    'Statement Save / FCD ช่วงที่มีเงินเข้า Dime':
        'Statement Save / FCD for the period money went into Dime',
    'พิสูจน์เงินต้นที่ยังจับคู่ไม่ได้':
        'Prove principal not matched yet',
    'Statement FCD / Save ช่วงที่ถอนเงิน':
        'Statement FCD / Save for the period of withdrawals',
    'ยืนยันปลายทางเงินออก':
        'Confirm where the money out went',
    'เงินต้นก่อน (แนะนำ)':
        'Principal first (suggested)',
    'Slip เงินออก #{a} · {b}':
        'Money-out slip #{a} · {b}',
    'ดึงอัตโนมัติจาก ธปท. -- ไม่ต้องเก็บไฟล์':
        'Fetched automatically from the Bank of Thailand -- no file to keep',
    'ยังไม่มีเรท {a} รายการ':
        '{a} items have no rate yet',
    'ใช้กับเงินต้น {a} ก้อน':
        'Used for {a} principal pools',
    'ขาย':
        'Sale',
    'Form 1042-S ปี {a}':
        'Form 1042-S for {a}',
    'หลักฐานภาษีที่ US หักไว้ (เครดิต DTA)':
        'Evidence of US tax withheld (DTA credit)',
    'Statement รายเดือน {a}':
        'Monthly statement {a}',
    'เงินเข้า / ขาย / ปันผลในเดือนนี้':
        'Deposits / sales / dividends in this month',
    'หลักฐานเงินต้น {a}':
        'Principal evidence {a}',
    'เอกสารยังขาด {a} รายการ (แท็บ 2 Checklist)':
        '{a} documents still missing (tab 2 Checklist)',
    'รอตรวจสอบ {a} รายการ (เงินเข้า/ออกที่จับคู่ไม่ได้) -- ควรเคลียร์ก่อนยื่น ดูที่ Source Ledger':
        '{a} items to review (deposits/withdrawals not matched) -- clear before filing, see Source Ledger',
    'ปันผล {a} รายการยังไม่มียอดก่อนหักภาษี (gross) -- ใช้ยอดสุทธิไปก่อน ควรนำเข้า statement เดือนนั้น':
        "{a} dividends have no gross amount (before tax) -- using the net amount for now; import that month's statement",
    '{a} รายการยังไม่มีเรท BOT':
        '{a} items have no BOT rate yet',
    'ยื่นแล้ว {a} -- เก็บเอกสารปีนี้ไว้ถึง {b} (อายุความ {c} ปี)':
        "Filed {a} -- keep this year's documents until {b} ({c}-year limitation)",
    'คำขอเอกสารที่ยังไม่ได้รับ {a} รายการ (แท็บ 6)':
        '{a} document requests not received yet (tab 6)',
    'เลยกำหนดยื่น ภ.ง.ด.90 ปี {be} แล้ว ({b})':
        'The ภ.ง.ด.90 filing deadline for year {be} has passed ({b})',
    ' · ผู้ใช้ยืนยันแล้ว':
        ' · confirmed by you',
    ' · ยังจับคู่ statement ไม่ได้':
        ' · statement not matched yet',
    'กำหนดยื่น ภ.ง.ด.90 ปี {be}: {b} (อีก {c} วัน; ยื่นออนไลน์มักได้ถึง 8 เม.ย.)':
        'ภ.ง.ด.90 filing deadline for year {be}: {b} ({c} days left; e-filing is usually allowed until 8 April)',
    'เงินได้ {a} -- {b}': 'Income {a} -- {b}',
    'เครดิตภาษีที่ถูกหักในต่างประเทศ (DTA ไทย-สหรัฐ)': 'Foreign tax credit (Thai–US DTA)',
    ' -- หลังหักภาษีที่ได้คืน': ' -- after the refunded tax',
    '(ประมาณ) ภาษีที่ต้องจ่ายเพิ่ม ที่อัตรา {a}': '(Estimate) extra tax to pay at rate {a}',
}
