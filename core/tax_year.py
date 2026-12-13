"""V5.1 -- Tax Year workspace (F7-F12): what a calendar tax year owes once money
has left Alpaca (rule ข), the document checklist behind it, a simple estimate, a
"what if I transfer X" simulation, ภ.ง.ด.90 export lines, and reminders.

Pure functions over frames the app already has:
    lots         core/tax_ledger.build_source_lots
    allocations  money_out_allocations (id, money_out_id, lot_id, amount_usd)
    money_out    money_out (id, out_date, kind, amount_usd, fx_rate, evidence_path, ...)
    fx_rates     fx_rates (rate_date, rate) -- fallback when a money-out has no rate

Rules used (handbook + the user's decisions, see docs/ROADMAP.md V5.0):
* a lot is taxable when remitted if it is income that arose from 1 Jan 2024
  (`taxable_on_remit` on the lot); principal, pre-2024 income, capital
  distributions and WHT refunds are not;
* dividends are declared GROSS (net received grossed up by the lot's gross/WHT
  ratio) and the US withholding is the DTA credit;
* a WHT refund (US "Income Reallocation", paid after year end) lowers the credit
  of the previous year's dividends pro rata (refund_share), never counted twice;
* the estimate is "top marginal rate x foreign income", credit capped at that rate
  x the dividend income -- an estimate, not a full-year tax computation.
This is a preparation aid, not tax advice.
"""

from __future__ import annotations

import io

import pandas as pd

from core import money_out as mo

THAI_YEAR_OFFSET = 543
BRACKETS = (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35)
STATUTE_YEARS = 5

INCOME_LINES = {  # lot kind -> (ภ.ง.ด.90 section, label)
    "gain": ("40(4)(ช)", "ผลประโยชน์จากการโอนหุ้น (กำไรขายหุ้นต่างประเทศ)"),
    "dividend": ("40(4)(ข)", "เงินปันผลต่างประเทศ (ยอดก่อนหักภาษี)"),
    "interest": ("40(4)(ก)", "ดอกเบี้ยต่างประเทศ"),
    "option_gain": ("40(8)", "กำไร Option (รอยืนยันประเภทเงินได้)"),
    "credit": ("40(8)", "เงินได้อื่น -- เครดิต (รอยืนยันประเภทเงินได้)"),
}
NOT_TAXABLE_REASON = {
    "principal": "เงินต้น -- ไม่ต้องยื่น",
    "before_2024": "ยกเว้น -- เกิดก่อน 2567",
    "wht_refund": "คืนภาษี US -- ลดเครดิตภาษีแทน",
    "capital_distribution": "คืนทุน -- ไม่ใช่เงินได้",
}
CHECK_STATUSES = ("have", "missing", "optional")
REQUEST_STATUSES = ("not_requested", "requested", "received")
REQUEST_LABEL = {"not_requested": "ยังไม่ขอ", "requested": "ขอแล้ว · รอคำตอบ", "received": "ได้รับแล้ว ✓"}

ITEM_COLUMNS = [
    "allocation_id", "money_out_id", "out_date", "out_kind", "lot_id", "kind", "symbol", "port", "lot_date",
    "usd", "fx_rate", "taxable", "line", "line_label", "reason", "gross_usd", "wht_usd", "gross_missing",
    "income_thb", "wht_thb", "included",
]


def thai_year(year: int) -> int:
    return int(year) + THAI_YEAR_OFFSET


def _rate_for(row, fx_rates):
    rate = row.get("fx_rate")
    if rate is not None and pd.notna(rate) and float(rate) > 0:
        return float(rate)
    if fx_rates is None or fx_rates.empty:
        return None
    from core.fx_rates import rate_on

    r, _ = rate_on(fx_rates, row["out_date"])
    return r


def _price(lot, usd: float, fx) -> dict:
    """Tax view of `usd` taken from one lot at rate `fx`."""
    kind = lot["kind"]
    taxable = bool(lot["taxable_on_remit"])
    if kind == "principal":
        reason = NOT_TAXABLE_REASON["principal"]
    elif bool(lot["arose_before_2024"]):
        reason = NOT_TAXABLE_REASON["before_2024"]
    elif not taxable:
        reason = NOT_TAXABLE_REASON.get(kind, "ไม่ต้องยื่น")
    else:
        reason = None
    line, label = INCOME_LINES.get(kind, (None, None)) if taxable else (None, None)
    gross, wht, missing = usd, 0.0, False
    if kind == "dividend":
        net = float(lot["amount_usd"])
        g, w = lot.get("gross_usd"), lot.get("wht_usd")
        if g is not None and pd.notna(g) and net > 0:
            ratio = usd / net
            gross = ratio * float(g)
            wht = ratio * float(w) if w is not None and pd.notna(w) else 0.0
        else:
            missing = True
    fx_ok = fx is not None and pd.notna(fx)
    return {
        "taxable": taxable, "line": line, "line_label": label, "reason": reason,
        "gross_usd": round(gross, 2), "wht_usd": round(wht, 2), "gross_missing": missing and taxable,
        "income_thb": round(gross * fx, 2) if taxable and fx_ok else (0.0 if not taxable else None),
        "wht_thb": round(wht * fx, 2) if fx_ok else None,
    }


def all_items(lots, allocations, money_out, fx_rates=None, exclusions=None) -> pd.DataFrame:
    """Every allocation priced for tax, all years (column `year` = money-out year)."""
    if allocations is None or allocations.empty or money_out is None or money_out.empty:
        return pd.DataFrame(columns=ITEM_COLUMNS + ["year"])
    excluded = set() if exclusions is None or exclusions.empty else set(exclusions["allocation_id"].astype(int))
    by_lot = lots.set_index("lot_id")
    mo_by_id = money_out.set_index("id")
    rows = []
    for _, a in allocations.iterrows():
        if a["lot_id"] not in by_lot.index or a["money_out_id"] not in mo_by_id.index:
            continue
        lot, out = by_lot.loc[a["lot_id"]], mo_by_id.loc[a["money_out_id"]]
        out_row = {"fx_rate": out.get("fx_rate"), "out_date": out["out_date"]}
        fx = _rate_for(out_row, fx_rates)
        priced = _price(lot, float(a["amount_usd"]), fx)
        rows.append({
            "allocation_id": int(a["id"]), "money_out_id": int(a["money_out_id"]),
            "out_date": pd.Timestamp(out["out_date"]), "out_kind": out["kind"], "lot_id": a["lot_id"],
            "kind": lot["kind"], "symbol": lot.get("symbol"), "port": lot.get("port"),
            "lot_date": pd.Timestamp(lot["date"]), "usd": round(float(a["amount_usd"]), 2), "fx_rate": fx,
            **priced, "included": priced["taxable"] and int(a["id"]) not in excluded,
        })
    df = pd.DataFrame(rows, columns=ITEM_COLUMNS)
    df["year"] = df["out_date"].dt.year
    return df.sort_values(["out_date", "money_out_id", "lot_date", "lot_id"]).reset_index(drop=True)


def year_items(items_all: pd.DataFrame, year: int) -> pd.DataFrame:
    return items_all[items_all["year"] == int(year)].reset_index(drop=True)


def refund_share(lots) -> dict:
    """{dividend year: fraction of that year's WHT the US later refunded}.
    A refund ("Income Reallocation", paid after year end) belongs to the
    dividends of the calendar year BEFORE it (else its own year, if the year before
    had no WHT); it is spread pro rata over every dividend of that year, so a
    dividend that is remitted claims only the WHT that was really kept."""
    divs = lots[lots["kind"] == "dividend"]
    wht_by_year = divs.groupby(divs["date"].dt.year)["wht_usd"].sum(min_count=1).fillna(0.0)
    refunded = {}
    for _, r in lots[lots["kind"] == "wht_refund"].iterrows():
        ry = pd.Timestamp(r["date"]).year
        base = ry - 1 if wht_by_year.get(ry - 1, 0) > 0 else ry
        refunded[base] = refunded.get(base, 0.0) + float(r["amount_usd"])
    return {y: min(amt / wht_by_year[y], 1.0) for y, amt in refunded.items() if wht_by_year.get(y, 0) > 0}


def refund_offsets(lots, items_all) -> dict:
    """{year filed: {"usd", "thb"}} -- the refunded part of the WHT on dividends
    claimed in that year (see refund_share); never counted twice."""
    out = {}
    if items_all is None or items_all.empty:
        return out
    share = refund_share(lots)
    divs = items_all[(items_all["kind"] == "dividend") & items_all["included"] & (items_all["wht_usd"] > 0)]
    for _, d in divs.iterrows():
        f = share.get(pd.Timestamp(d["lot_date"]).year, 0.0)
        if not f:
            continue
        take = float(d["wht_usd"]) * f
        y = out.setdefault(int(d["year"]), {"usd": 0.0, "thb": 0.0})
        y["usd"] = round(y["usd"] + take, 2)
        if d["fx_rate"] is not None and pd.notna(d["fx_rate"]):
            y["thb"] = round(y["thb"] + take * float(d["fx_rate"]), 2)
    return out


def year_summary(items: pd.DataFrame, refund_offset: dict | None = None) -> dict:
    """Totals for one year's items. THB lines only count included taxable items."""
    inc = items[items["included"]] if not items.empty else items
    lines = []
    for kind, (line, label) in INCOME_LINES.items():
        part = inc[inc["kind"] == kind] if not inc.empty else inc
        if part.empty:
            continue
        lines.append({"line": line, "label": label, "kind": kind, "usd": round(float(part["gross_usd"].sum()), 2),
                      "thb": round(float(part["income_thb"].fillna(0).sum()), 2), "count": int(len(part))})
    wht_thb = round(float(inc["wht_thb"].fillna(0).sum()), 2) if not inc.empty else 0.0
    offset_thb = (refund_offset or {}).get("thb", 0.0)
    div = [l for l in lines if l["kind"] == "dividend"]

    def usd_where(mask):
        return round(float(items.loc[mask, "usd"].sum()), 2) if not items.empty else 0.0

    return {
        "lines": lines,
        "total_income_thb": round(sum(l["thb"] for l in lines), 2),
        "dividend_gross_thb": div[0]["thb"] if div else 0.0,
        "wht_thb": wht_thb,
        "refund_offset_thb": round(offset_thb, 2),
        "credit_thb": round(max(wht_thb - offset_thb, 0.0), 2),
        "out_usd": round(float(items["usd"].sum()), 2) if not items.empty else 0.0,
        "principal_usd": usd_where(items["kind"] == "principal") if not items.empty else 0.0,
        "not_taxable_usd": usd_where(~items["taxable"]) if not items.empty else 0.0,
        "taxable_usd": usd_where(items["included"]) if not items.empty else 0.0,
        "excluded_usd": usd_where(items["taxable"] & ~items["included"]) if not items.empty else 0.0,
        "gross_missing": int(inc["gross_missing"].sum()) if not inc.empty else 0,
        "missing_rate": int(items["fx_rate"].isna().sum()) if not items.empty else 0,
    }


def estimate(summary: dict, top_rate: float) -> dict:
    """Thai tax at the top marginal rate, minus the DTA credit (capped at the Thai
    tax on the dividend income)."""
    rate = float(top_rate)
    gross_tax = round(summary["total_income_thb"] * rate, 2)
    cap = round(summary["dividend_gross_thb"] * rate, 2)
    credit = round(min(summary["credit_thb"], cap), 2)
    return {"rate": rate, "gross_tax": gross_tax, "credit": credit, "credit_capped": summary["credit_thb"] > cap + 0.005,
            "credit_cap": cap, "net": round(max(gross_tax - credit, 0.0), 2)}


def simulate(lots, allocations, amount_usd: float, out_date, fx_rate: float, top_rate: float) -> list[dict]:
    """Compare the two automatic cutting rules for a transfer that hasn't happened."""
    by_lot = lots.set_index("lot_id")
    results = []
    for rule, label in (("principal", "เงินต้นก่อน (แนะนำ)"), ("profit", "กำไรเก่าสุดก่อน")):
        s = mo.suggest_allocation(lots, allocations, amount_usd, out_date, rule=rule)
        rows = []
        for i, p in enumerate(s["allocations"]):
            lot = by_lot.loc[p["lot_id"]]
            rows.append({"allocation_id": -1 - i, "money_out_id": 0, "kind": lot["kind"], "usd": p["amount_usd"],
                         "lot_date": pd.Timestamp(lot["date"]), "fx_rate": fx_rate,
                         **_price(lot, float(p["amount_usd"]), fx_rate)})
        items = pd.DataFrame(rows, columns=["allocation_id", "money_out_id", "kind", "usd", "lot_date", "fx_rate",
                                            "taxable", "line", "line_label", "reason", "gross_usd", "wht_usd",
                                            "gross_missing", "income_thb", "wht_thb"])
        items["included"] = items["taxable"].astype(bool)
        summ = year_summary(items)
        by_kind = items.groupby("kind")["usd"].sum().round(2).to_dict() if not items.empty else {}
        results.append({"rule": rule, "label": label, "picks": s["allocations"], "shortfall": s["shortfall"],
                        "by_kind": by_kind, "taxable_thb": summ["total_income_thb"],
                        "estimate": estimate(summ, top_rate)})
    return results


def proven_principal_left(lots, allocations) -> float:
    rem = mo.remaining(lots, allocations)
    p = lots[(lots["kind"] == "principal") & lots["evidence"].map(mo._is_proven)]
    return round(float(p["lot_id"].map(rem).fillna(0).clip(lower=0).sum()), 2)


# ---------------------------------------------------------------------------
# Year status, deadlines
# ---------------------------------------------------------------------------

def year_status(items: pd.DataFrame, filed_date=None) -> str:
    """filed | not_yet (no money left Alpaca that year) | no_income | preparing."""
    if filed_date is not None and pd.notna(filed_date) and str(filed_date):
        return "filed"
    if items is None or items.empty:
        return "not_yet"
    if not items["included"].any():
        return "no_income"
    return "preparing"


YEAR_STATUS_LABEL = {
    "filed": "ยื่นแล้ว ✓", "not_yet": "ยังไม่เกิด (ไม่มีเงินโอนกลับไทย)",
    "no_income": "มีเงินออก แต่ไม่มีเงินได้ต้องยื่น", "preparing": "กำลังเตรียม",
}


def filing_deadline(year: int) -> pd.Timestamp:
    """ภ.ง.ด.90 paper deadline (31 Mar of the next year; e-filing usually +8 days)."""
    return pd.Timestamp(int(year) + 1, 3, 31)


def statute_end(filed_date) -> pd.Timestamp:
    return pd.Timestamp(filed_date) + pd.DateOffset(years=STATUTE_YEARS)


# ---------------------------------------------------------------------------
# Document checklist
# ---------------------------------------------------------------------------

CHECK_COLUMNS = ["group", "item_key", "label", "detail", "status", "auto_status", "evidence_path", "path_hint", "note"]
GROUPS = {
    "remit": "เงินออก / โอนกลับไทย",
    "principal": "เงินต้น -- เส้นทาง Save → FCD → Alpaca",
    "monthly": "Statement รายเดือน Dime/Alpaca",
    "gain": "กำไรขายหุ้น / Option",
    "dividend": "เงินปันผล",
}


def checklist(year: int, items: pd.DataFrame, lots, money_out, links=None, bank=None, cash=None,
              overrides=None) -> pd.DataFrame:
    """Documents a reviewer would ask for, built from what this year's money-outs
    were cut from. `overrides` = tax_checklist rows (status / path the user set)."""
    from core import tax_view as tv

    rows = []

    def add(group, key, label, detail, have_path=None, hint=None, auto=None):
        auto = auto or ("have" if have_path else "missing")
        rows.append({"group": group, "item_key": key, "label": label, "detail": detail, "status": auto,
                     "auto_status": auto, "evidence_path": have_path, "path_hint": hint, "note": None})

    if items is None or items.empty:
        return pd.DataFrame(columns=CHECK_COLUMNS)
    by_lot = lots.set_index("lot_id")
    outs = money_out[money_out["id"].isin(items["money_out_id"].unique())].sort_values("out_date")
    for _, o in outs.iterrows():
        d = pd.Timestamp(o["out_date"])
        ev = o.get("evidence_path") if isinstance(o.get("evidence_path"), str) and o.get("evidence_path") else None
        add("remit", f"slip:{int(o['id'])}", f"Slip เงินออก #{int(o['id'])} · {tv.OUT_KIND_LABEL.get(o['kind'], o['kind'])}",
            f"{d:%Y-%m-%d} · ${float(o['amount_usd']):,.2f}", ev, tv.evidence_path_for(o["kind"], d))
    no_rate = int(items["fx_rate"].isna().sum())
    add("remit", "bot_rates", "เรท BOT ของทุกรายการ", "ดึงอัตโนมัติจาก ธปท. -- ไม่ต้องเก็บไฟล์" if not no_rate
        else f"ยังไม่มีเรท {no_rate} รายการ", None, None, auto="have" if not no_rate else "missing")

    months = set()
    principal = items[items["kind"] == "principal"]
    files = {}
    for lot_id in principal["lot_id"].unique():
        lot = by_lot.loc[lot_id]
        months.add(pd.Timestamp(lot["date"]).strftime("%Y-%m"))
        cid = int(str(lot_id).split("-", 1)[1])
        steps = tv.principal_route(cid, links, bank, cash) if links is not None and bank is not None else []
        paths = [s["evidence"] for s in steps if isinstance(s.get("evidence"), str) and s["evidence"]]
        if paths:
            for pth in paths:
                files.setdefault(pth, []).append(lot_id)
        else:
            ev = lot.get("evidence")
            add("principal", f"principal_proof:{lot_id}", f"หลักฐานเงินต้น {lot_id}",
                f"{pd.Timestamp(lot['date']):%Y-%m-%d} · ${float(lot['amount_usd']):,.2f}"
                + (" · ผู้ใช้ยืนยันแล้ว" if isinstance(ev, str) and ev.startswith("user:") else " · ยังจับคู่ statement ไม่ได้"),
                None, "5-Principal/", auto="missing")
    for pth, lot_ids in sorted(files.items()):
        add("principal", f"bank:{pth}", f"Statement {pth.split('/')[1] if pth.count('/') >= 2 else 'KKP'}",
            f"ใช้กับเงินต้น {len(lot_ids)} ก้อน", pth, pth)

    gains = items[items["included"] & items["kind"].isin(["gain", "option_gain"])]
    for lot_id in gains["lot_id"].unique():
        lot = by_lot.loc[lot_id]
        months.add(pd.Timestamp(lot["date"]).strftime("%Y-%m"))
        what = "Option" if lot["kind"] == "option_gain" else "ขาย"
        add("gain", f"confirm:{lot_id}", f"Confirmation Note {what} {lot.get('symbol') or ''} ({lot_id})",
            f"{pd.Timestamp(lot['date']):%Y-%m-%d} · {lot.get('origin') or ''}", None, "4-Trades/ConfirmNote/")

    divs = items[items["included"] & items["kind"].isin(["dividend", "interest"])]
    for y in sorted({pd.Timestamp(d).year for d in divs.loc[divs["kind"] == "dividend", "lot_date"]}):
        add("dividend", f"1042s:{y}", f"Form 1042-S ปี {y}", "หลักฐานภาษีที่ US หักไว้ (เครดิต DTA)",
            None, f"6-Dividend/1042-S_{y}.pdf")
    for d in divs["lot_date"]:
        months.add(pd.Timestamp(d).strftime("%Y-%m"))
    for m in sorted(months):
        add("monthly", f"alpaca_monthly:{m}", f"Statement รายเดือน {m}", "เงินเข้า / ขาย / ปันผลในเดือนนี้",
            None, "4-Trades/Monthly/")

    df = pd.DataFrame(rows, columns=CHECK_COLUMNS)
    if overrides is not None and not overrides.empty:
        ov = overrides[overrides["tax_year"] == int(year)].set_index("item_key")
        for i, r in df.iterrows():
            if r["item_key"] in ov.index:
                o = ov.loc[r["item_key"]]
                df.at[i, "status"] = o["status"]
                if isinstance(o.get("evidence_path"), str) and o["evidence_path"]:
                    df.at[i, "evidence_path"] = o["evidence_path"]
                df.at[i, "note"] = o.get("note")
    order = {g: i for i, g in enumerate(GROUPS)}
    return df.sort_values("group", key=lambda s: s.map(order), kind="stable").reset_index(drop=True)


def checklist_progress(check: pd.DataFrame) -> dict:
    if check is None or check.empty:
        return {"have": 0, "missing": 0, "optional": 0, "required": 0}
    c = check["status"].value_counts().to_dict()
    return {"have": c.get("have", 0), "missing": c.get("missing", 0), "optional": c.get("optional", 0),
            "required": c.get("have", 0) + c.get("missing", 0)}


# ---------------------------------------------------------------------------
# Document requests (F12) and reminders
# ---------------------------------------------------------------------------

_SIDE_DOC = {
    "save_out": ("Statement Save ••3094", "KKP", "เงินต้น (บาทออกจากไทย)"),
    "fcd_in": ("Statement FCD ••3493", "KKP", "เงินต้น (USD เข้า FCD)"),
    "fcd_out": ("Statement FCD ••3493", "KKP", "เงินต้น (USD ออกไป Dime)"),
    "alpaca_deposit": ("Statement Save / FCD ช่วงที่มีเงินเข้า Dime", "KKP", "พิสูจน์เงินต้นที่ยังจับคู่ไม่ได้"),
    "alpaca_withdrawal": ("Statement FCD / Save ช่วงที่ถอนเงิน", "KKP", "ยืนยันปลายทางเงินออก"),
}


def _month_ranges(months: list[str]) -> str:
    ps = sorted(pd.Period(m, "M") for m in set(months))
    out, start, prev = [], None, None
    for p in ps:
        if start is None:
            start = prev = p
        elif p == prev + 1:
            prev = p
        else:
            out.append(str(start) if start == prev else f"{start} – {prev}")
            start = prev = p
    if start is not None:
        out.append(str(start) if start == prev else f"{start} – {prev}")
    return ", ".join(out)


def suggested_requests(unmatched: pd.DataFrame, resolutions: pd.DataFrame | None = None) -> pd.DataFrame:
    """Missing statements implied by unmatched principal-path items the user hasn't
    resolved yet, one row per document with the months it is missing for."""
    cols = ["document", "period", "use_for", "request_from", "items"]
    if unmatched is None or unmatched.empty:
        return pd.DataFrame(columns=cols)
    u = unmatched.copy()
    if resolutions is not None and not resolutions.empty:
        done = set(zip(resolutions["item_side"], resolutions["item_id"].astype(int)))
        u = u[[(s, int(i)) not in done for s, i in zip(u["side"], u["id"])]]
    if u.empty:
        return pd.DataFrame(columns=cols)
    u["month"] = pd.to_datetime(u["date"]).dt.strftime("%Y-%m")
    u["doc"] = u["side"].map(lambda s: _SIDE_DOC.get(s, (s, "", ""))[0])
    rows = []
    for doc, g in u.groupby("doc", sort=False):
        side = g["side"].iloc[0]
        rows.append({"document": doc, "period": _month_ranges(list(g["month"])), "use_for": _SIDE_DOC.get(side, ("", "", ""))[2],
                     "request_from": _SIDE_DOC.get(side, ("", "", ""))[1], "items": int(len(g))})
    return pd.DataFrame(rows, columns=cols)


def alerts(year: int, summary: dict, check: pd.DataFrame, review_count: int, requests: pd.DataFrame,
           status: str, filed_date=None, today=None) -> list[dict]:
    """[{level: warn|info, text}] for the banner on top of the Tax Year page."""
    today = pd.Timestamp(today or pd.Timestamp.today()).normalize()
    out = []
    prog = checklist_progress(check)
    if status in ("preparing", "no_income") and prog["missing"]:
        out.append({"level": "warn", "text": f"เอกสารยังขาด {prog['missing']} รายการ (แท็บ 2 Checklist)"})
    if review_count:
        out.append({"level": "warn", "text": f"รอตรวจสอบ {review_count} รายการ (เงินเข้า/ออกที่จับคู่ไม่ได้) -- ควรเคลียร์ก่อนยื่น ดูที่ Source Ledger"})
    if summary.get("gross_missing"):
        out.append({"level": "warn", "text": f"ปันผล {summary['gross_missing']} รายการยังไม่มียอดก่อนหักภาษี (gross) -- ใช้ยอดสุทธิไปก่อน ควรนำเข้า statement เดือนนั้น"})
    if summary.get("missing_rate"):
        out.append({"level": "warn", "text": f"{summary['missing_rate']} รายการยังไม่มีเรท BOT"})
    if requests is not None and not requests.empty:
        open_req = requests[requests["status"] != "received"]
        if len(open_req):
            out.append({"level": "info", "text": f"คำขอเอกสารที่ยังไม่ได้รับ {len(open_req)} รายการ (แท็บ 6)"})
    if status == "preparing":
        dl = filing_deadline(year)
        days = (dl - today).days
        if days < 0:
            out.append({"level": "warn", "text": f"เลยกำหนดยื่น ภ.ง.ด.90 ปี {thai_year(year)} แล้ว ({dl:%Y-%m-%d})"})
        elif days <= 120:
            out.append({"level": "warn", "text": f"กำหนดยื่น ภ.ง.ด.90 ปี {thai_year(year)}: {dl:%Y-%m-%d} (อีก {days} วัน; ยื่นออนไลน์มักได้ถึง 8 เม.ย.)"})
    if status == "filed" and filed_date:
        end = statute_end(filed_date)
        out.append({"level": "info", "text": f"ยื่นแล้ว {str(filed_date)[:10]} -- เก็บเอกสารปีนี้ไว้ถึง {end:%Y-%m-%d} (อายุความ {STATUTE_YEARS} ปี)"})
    return out


# ---------------------------------------------------------------------------
# Export (F11)
# ---------------------------------------------------------------------------

def pnd90_lines(summary: dict, est: dict | None = None) -> pd.DataFrame:
    rows = [{"ช่องใน ภ.ง.ด.90": f"เงินได้ {l['line']} -- {l['label']}", "บาท": l["thb"]} for l in summary["lines"]]
    rows.append({"ช่องใน ภ.ง.ด.90": "เครดิตภาษีที่ถูกหักในต่างประเทศ (DTA ไทย-สหรัฐ)"
                 + (" -- หลังหักภาษีที่ได้คืน" if summary["refund_offset_thb"] else ""), "บาท": summary["credit_thb"]})
    if est is not None:
        rows.append({"ช่องใน ภ.ง.ด.90": f"(ประมาณ) ภาษีที่ต้องจ่ายเพิ่ม ที่อัตรา {est['rate']:.0%}", "บาท": est["net"]})
    return pd.DataFrame(rows)


def export_workbook(year: int, items: pd.DataFrame, summary: dict, est: dict, check: pd.DataFrame,
                    requests: pd.DataFrame | None = None) -> bytes:
    """Excel summary for filling ภ.ง.ด.90: lines, every item, checklist, requests."""
    buf = io.BytesIO()
    it = items.copy()
    for c in ("out_date", "lot_date"):
        if c in it:
            it[c] = pd.to_datetime(it[c]).dt.strftime("%Y-%m-%d")
    it = it.rename(columns={
        "out_date": "วันที่เงินออก", "money_out_id": "เงินออก #", "lot_id": "ก้อนเงิน", "kind": "ประเภท",
        "symbol": "Symbol", "lot_date": "วันที่เกิด", "usd": "USD", "fx_rate": "เรท BOT", "line": "มาตรา",
        "reason": "เหตุผลที่ไม่ต้องยื่น", "gross_usd": "Gross USD", "wht_usd": "WHT USD", "income_thb": "เงินได้ (บาท)",
        "wht_thb": "WHT (บาท)", "included": "รวมยื่น",
    })
    keep = ["วันที่เงินออก", "เงินออก #", "ก้อนเงิน", "ประเภท", "Symbol", "วันที่เกิด", "USD", "เรท BOT", "มาตรา",
            "Gross USD", "WHT USD", "เงินได้ (บาท)", "WHT (บาท)", "รวมยื่น", "เหตุผลที่ไม่ต้องยื่น"]
    ck = check.copy() if check is not None else pd.DataFrame(columns=CHECK_COLUMNS)
    ck["group"] = ck["group"].map(GROUPS).fillna(ck["group"])
    ck["status"] = ck["status"].map({"have": "มีแล้ว", "missing": "ขาด", "optional": "ไม่บังคับ"}).fillna(ck["status"])
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        head = pd.DataFrame([
            {"รายการ": "ปีภาษี", "ค่า": f"{thai_year(year)} ({year})"},
            {"รายการ": "เงินได้ต่างประเทศที่ต้องยื่น (บาท)", "ค่า": summary["total_income_thb"]},
            {"รายการ": "เครดิตภาษี DTA (บาท)", "ค่า": summary["credit_thb"]},
            {"รายการ": "อัตราภาษีขั้นสูงสุดที่ใช้ประมาณ", "ค่า": f"{est['rate']:.0%}"},
            {"รายการ": "ประมาณภาษีที่ต้องจ่ายเพิ่ม (บาท)", "ค่า": est["net"]},
            {"รายการ": "หมายเหตุ", "ค่า": "เครื่องมือช่วยเตรียมข้อมูล ไม่ใช่คำแนะนำภาษี"},
        ])
        head.to_excel(xw, sheet_name="สรุป", index=False)
        pnd90_lines(summary, est).to_excel(xw, sheet_name="ภ.ง.ด.90", index=False)
        it[[c for c in keep if c in it]].to_excel(xw, sheet_name="รายการ", index=False)
        ck.rename(columns={"group": "กลุ่ม", "label": "เอกสาร", "detail": "รายละเอียด", "status": "สถานะ",
                           "evidence_path": "ที่อยู่ไฟล์ (Dropbox/Dime (Tax)/)"})[
            ["กลุ่ม", "เอกสาร", "รายละเอียด", "สถานะ", "ที่อยู่ไฟล์ (Dropbox/Dime (Tax)/)"]
        ].to_excel(xw, sheet_name="รายการเอกสาร", index=False)
        if requests is not None and not requests.empty:
            r = requests.copy()
            r["status"] = r["status"].map(REQUEST_LABEL).fillna(r["status"])
            r[["document", "period", "use_for", "request_from", "channel", "requested_on", "status"]].rename(columns={
                "document": "เอกสาร", "period": "ช่วงที่ขาด", "use_for": "ใช้เป็นหลักฐาน", "request_from": "ขอจาก",
                "channel": "ช่องทาง", "requested_on": "วันที่ขอ", "status": "สถานะ"}).to_excel(
                xw, sheet_name="คำขอเอกสาร", index=False)
        for ws in xw.book.worksheets:
            for col in ws.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(10, width + 2), 70)
    return buf.getvalue()
