"""V5.0 -- read models for the three Tax pages (Tax Dashboard, Money Out, Source Ledger).

Pure functions: they take the frames core/db + core/tax_ledger already produce and
shape them for display, so the Streamlit pages stay thin (CLAUDE.md) and every number
on screen is unit-tested here.

Tax status of a lot (the four colours of mockup v2):
    principal -- deposit with bank evidence or the user's confirmation
    review    -- deposit with no evidence yet ("รอตรวจสอบ"; not counted as principal)
    exempt    -- income that arose before 1 Jan 2024 (not taxable when remitted)
    taxable   -- income from 2024 on (taxable in the year it is brought into Thailand)
    loss      -- a losing sale / option; never offsets anything
"""

from __future__ import annotations

import pandas as pd

from core import money_out as mo

STATUS_LABEL = {
    "principal": "เงินต้น", "review": "รอตรวจสอบ", "exempt": "ไม่ต้องยื่น (ก่อน 2567 / คืนทุน / คืนภาษี)",
    "taxable": "ต้องยื่นเมื่อโอน", "loss": "ขาดทุน (ไม่หักลบ)",
}
KIND_LABEL = {
    "principal": "เงินต้น", "gain": "กำไรขายหุ้น", "loss": "ขาดทุนขายหุ้น", "dividend": "ปันผล",
    "interest": "ดอกเบี้ย", "option_gain": "กำไร Option", "option_loss": "ขาดทุน Option",
    "wht_refund": "คืนภาษีหัก ณ ที่จ่าย", "credit": "เครดิต", "capital_distribution": "คืนทุน (Capital Distribution)",
}
OUT_KIND_LABEL = {"remit": "โอนกลับไทย", "nern_card": "บัตร Nern", "other": "อื่นๆ"}
INCOME_KINDS = ("gain", "dividend", "interest", "option_gain", "wht_refund", "credit", "capital_distribution")


def lot_status(row) -> str:
    if row["kind"] == "principal":
        return "principal" if mo._is_proven(row.get("evidence")) else "review"
    if not row["allocatable"]:
        return "loss"
    if row["arose_before_2024"] or not row.get("taxable_on_remit", True):
        return "exempt"
    return "taxable"


def ledger_table(lots: pd.DataFrame, allocations: pd.DataFrame) -> pd.DataFrame:
    """Every lot with status, original / used / remaining. Losses show used 0."""
    df = lots.copy()
    df["status"] = df.apply(lot_status, axis=1)
    used = (allocations.groupby("lot_id")["amount_usd"].sum()
            if allocations is not None and not allocations.empty else pd.Series(dtype=float))
    df["used_usd"] = df["lot_id"].map(used).fillna(0.0).round(2)
    df["remaining_usd"] = (df["amount_usd"] - df["used_usd"]).where(df["allocatable"], 0.0).round(2)
    df["kind_label"] = df["kind"].map(KIND_LABEL).fillna(df["kind"])
    df["status_label"] = df["status"].map(STATUS_LABEL)
    df["port"] = df["port"].fillna("—")
    gross = df["gross_usd"] if "gross_usd" in df else pd.Series(None, index=df.index)
    wht = df["wht_usd"] if "wht_usd" in df else pd.Series(None, index=df.index)
    derived = [
        (f"gross ${g:,.2f} − WHT ${w or 0:,.2f}" if k == "dividend" and pd.notna(g)
         else "ดอกเบี้ยเงินสด" if k == "interest" else None)
        for k, g, w in zip(df["kind"], gross, wht)
    ]
    if "origin" not in df:
        df["origin"] = None
    df["origin"] = df["origin"].where(df["origin"].notna() & (df["origin"] != ""), pd.Series(derived, index=df.index))
    return df


def filter_ledger(table: pd.DataFrame, port: str = "all", year=None) -> pd.DataFrame:
    """port: 'all' | 'Principal' | 'Review' | an allocation type / 'Option' / 'Cash'."""
    t = table
    if year is not None:
        t = t[t["tax_year"] == int(year)]
    if port == "Principal":
        t = t[t["kind"] == "principal"]
    elif port == "Review":
        t = t[t["status"] == "review"]
    elif port != "all":
        t = t[t["port"] == port]
    return t


def group_by_month(table: pd.DataFrame) -> pd.DataFrame:
    """Many small principal transfers -> one row per month x kind x status."""
    g = table.assign(month=table["date"].dt.strftime("%Y-%m"))
    out = g.groupby(["month", "kind_label", "status_label"], as_index=False).agg(
        lots=("lot_id", "count"), amount_usd=("amount_usd", "sum"),
        used_usd=("used_usd", "sum"), remaining_usd=("remaining_usd", "sum"))
    return out.sort_values(["month", "kind_label"], ascending=[False, True]).round(2)


def money_out_table(money_out: pd.DataFrame, allocations: pd.DataFrame, table: pd.DataFrame) -> pd.DataFrame:
    """One row per money-out with its split by status and the lots it came from."""
    if money_out is None or money_out.empty:
        return pd.DataFrame(columns=["id", "out_date", "kind_label", "amount_usd", "fx_rate", "amount_thb",
                                     "split", "detail", "evidence_path", "taxable_usd", "taxable_thb"])
    status = table.set_index("lot_id")["status"]
    rows = []
    for _, m in money_out.iterrows():
        a = allocations[allocations["money_out_id"] == m["id"]] if not allocations.empty else allocations
        by_status = {}
        for _, x in a.iterrows():
            st = status.get(x["lot_id"], "?")
            by_status[st] = by_status.get(st, 0.0) + float(x["amount_usd"])
        taxable = by_status.get("taxable", 0.0) if m["kind"] == "remit" else 0.0
        rate = m["fx_rate"] if pd.notna(m["fx_rate"]) else None
        rows.append({
            "id": int(m["id"]), "out_date": m["out_date"], "kind": m["kind"],
            "kind_label": OUT_KIND_LABEL.get(m["kind"], m["kind"]),
            "amount_usd": float(m["amount_usd"]), "fx_rate": rate,
            "amount_thb": None if rate is None else round(float(m["amount_usd"]) * rate, 2),
            "split": " · ".join(f"{STATUS_LABEL.get(k, k)} ${v:,.2f}" for k, v in by_status.items()),
            "detail": " · ".join(f"{x['lot_id']} ${float(x['amount_usd']):,.2f}" for _, x in a.iterrows()),
            "evidence_path": m.get("evidence_path"), "taxable_usd": round(taxable, 2),
            "taxable_thb": None if rate is None else round(taxable * rate, 2),
        })
    return pd.DataFrame(rows).sort_values(["out_date", "id"], ascending=False).reset_index(drop=True)


def lot_trace(lot_id: str, allocations: pd.DataFrame, money_out: pd.DataFrame) -> pd.DataFrame:
    """Which money-outs used this lot."""
    if allocations is None or allocations.empty:
        return pd.DataFrame(columns=["money_out_id", "out_date", "kind_label", "amount_usd"])
    a = allocations[allocations["lot_id"] == lot_id]
    t = a.merge(money_out[["id", "out_date", "kind"]], left_on="money_out_id", right_on="id", how="left")
    t["kind_label"] = t["kind"].map(OUT_KIND_LABEL)
    return t[["money_out_id", "out_date", "kind_label", "amount_usd"]].sort_values("out_date")


def principal_route(deposit_id: int, links: pd.DataFrame, bank: pd.DataFrame, cash: pd.DataFrame) -> list[dict]:
    """Steps of the money path behind one Alpaca deposit (empty = not linked).
    Route A: Save -> Alpaca directly. Route B: FCD -> Alpaca (plus the Save -> FCD
    conversion when the FCD money can be traced to a same-amount FCD transfer-in)."""
    if links is None or links.empty:
        return []
    l = links[(links["to_side"] == "alpaca_deposit") & (links["to_id"] == deposit_id)]
    if l.empty:
        return []
    l = l.iloc[0]
    bank_by_id = bank.set_index("id")
    dep = cash.set_index("id").loc[deposit_id]
    steps = []
    src = bank_by_id.loc[int(l["from_id"])]
    if l["from_side"] == "save_out":
        steps.append({"step": "Save", "date": src["trade_date"], "amount": f"−฿{src['amount']:,.2f}",
                      "note": f"โอนออกจากไทย · เรทจริง {l['fx_rate']:.2f} ฿/$", "evidence": src.get("evidence_path")})
    else:
        feed = links[(links["to_side"] == "fcd_in") & (links["to_amount"].round(2) == round(float(src["amount"]), 2))
                     & (links["to_date"] <= src["trade_date"])]
        if not feed.empty:
            f = feed.iloc[-1]
            save_ev = bank_by_id.loc[int(f["from_id"]), "evidence_path"] \
                if "evidence_path" in bank_by_id and int(f["from_id"]) in bank_by_id.index else None
            steps.append({"step": "Save", "date": f["from_date"], "amount": f"−฿{f['from_amount']:,.2f}",
                          "note": f"โอนเข้า FCD · เรทจริง {f['fx_rate']:.2f} ฿/$", "evidence": save_ev})
        steps.append({"step": "FCD", "date": src["trade_date"], "amount": f"−${src['amount']:,.2f}",
                      "note": "โอนออกไป Dime", "evidence": src.get("evidence_path")})
    steps.append({"step": "Alpaca (STKSWI)", "date": dep["trade_date"], "amount": f"+${dep['amount_usd']:,.2f}",
                  "note": "เงินเข้าบัญชีหุ้น", "evidence": dep.get("evidence_path")})
    return steps


def review_items(unmatched: pd.DataFrame, resolutions: pd.DataFrame) -> pd.DataFrame:
    """Unmatched principal-path items with the user's decision (if any)."""
    u = unmatched.copy()
    if resolutions is not None and not resolutions.empty:
        r = resolutions.rename(columns={"item_side": "side", "item_id": "id"})[["side", "id", "resolution", "note",
                                                                                "evidence_path"]]
        u = u.merge(r, on=["side", "id"], how="left")
    else:
        u["resolution"] = None
        u["note"] = None
        u["evidence_path"] = None
    return u


def dashboard_metrics(table: pd.DataFrame, allocations: pd.DataFrame, money_out: pd.DataFrame,
                      reviews: pd.DataFrame, year=None, port: str = "all") -> dict:
    """Card figures. `year` filters lots by the year they arose and money-outs by the
    year they happened; `port` filters lots (and the money-out split) by port."""
    t = filter_ledger(table, port)
    lots_y = t if year is None else t[t["tax_year"] == int(year)]
    rem = lots_y.groupby("status")["remaining_usd"].sum()

    mo_rows = money_out if year is None or money_out.empty else money_out[money_out["out_date"].dt.year == int(year)]
    a = allocations.merge(mo_rows[["id", "kind"]], left_on="money_out_id", right_on="id") \
        if allocations is not None and not allocations.empty and not mo_rows.empty else pd.DataFrame(
            columns=["lot_id", "amount_usd", "kind"])
    st = t.set_index("lot_id")
    a = a[a["lot_id"].isin(st.index)]
    a = a.assign(status=a["lot_id"].map(st["status"]))
    remit = a[a["kind"] == "remit"]
    remit_split = remit.groupby("status")["amount_usd"].sum()

    wht_total = float(lots_y.loc[lots_y["kind"] == "dividend", "wht_usd"].fillna(0).sum())
    div = st[st["kind"] == "dividend"]
    wht_used = 0.0
    for _, x in remit[remit["lot_id"].isin(div.index)].iterrows():
        lot = div.loc[x["lot_id"]]
        if lot["amount_usd"] and pd.notna(lot["wht_usd"]):
            wht_used += float(lot["wht_usd"]) * float(x["amount_usd"]) / float(lot["amount_usd"])

    pending = reviews[reviews["resolution"].isna() | (reviews["resolution"] == "awaiting_docs")] \
        if reviews is not None and not reviews.empty else pd.DataFrame()
    return {
        "principal_remaining": round(float(rem.get("principal", 0.0)), 2),
        "unproven_principal": round(float(rem.get("review", 0.0)), 2),
        "taxable_remaining": round(float(rem.get("taxable", 0.0)), 2),
        "exempt_remaining": round(float(rem.get("exempt", 0.0)), 2),
        "losses": round(float(lots_y.loc[lots_y["status"] == "loss", "amount_usd"].sum()), 2),
        "remitted_total": round(float(remit["amount_usd"].sum()), 2),
        "remitted_split": {k: round(float(v), 2) for k, v in remit_split.items()},
        "nern_total": round(float(a.loc[a["kind"] == "nern_card", "amount_usd"].sum()), 2),
        "wht_total": round(wht_total, 2), "wht_used": round(wht_used, 2),
        "review_count": int(len(pending)),
    }


def port_table(table: pd.DataFrame, year=None) -> pd.DataFrame:
    """Income (gains, dividends, options, interest) per port: arisen / used / remaining."""
    t = table[table["kind"].isin(INCOME_KINDS)]
    if year is not None:
        t = t[t["tax_year"] == int(year)]
    g = t.groupby("port", as_index=False).agg(arisen_usd=("amount_usd", "sum"), used_usd=("used_usd", "sum"),
                                               remaining_usd=("remaining_usd", "sum"))
    total = pd.DataFrame([{"port": "รวม", "arisen_usd": g["arisen_usd"].sum(), "used_usd": g["used_usd"].sum(),
                           "remaining_usd": g["remaining_usd"].sum()}])
    return pd.concat([g.sort_values("arisen_usd", ascending=False), total], ignore_index=True).round(2)


DROPBOX_ROOT = "Dime (Tax)"  # evidence paths are stored relative to Dropbox/Dime (Tax)/


def dropbox_url(rel_path: str | None) -> str | None:
    """Dropbox web link for a stored evidence path: opens the file's preview in the
    browser (any device, logged in to Dropbox). A folder path opens the folder."""
    if not rel_path or not str(rel_path).strip():
        return None
    from urllib.parse import quote

    rel = str(rel_path).strip().strip("/").replace("\\", "/")
    folder, _, name = rel.rpartition("/")
    base = "https://www.dropbox.com/home/" + quote(DROPBOX_ROOT)
    if "." not in name:  # a folder
        return f"{base}/{quote(rel)}"
    return f"{base}/{quote(folder)}?preview={quote(name)}" if folder else f"{base}?preview={quote(name)}"


def evidence_path_for(kind: str, out_date) -> str:
    """Suggested Dropbox path (relative to Dropbox/Dime (Tax)/) for a money-out's slip."""
    d = pd.Timestamp(out_date)
    if kind == "nern_card":
        return f"Nern-9574/{d.year}/nern_{d:%Y%m%d}.png"
    return f"1-Remittance/{d.year}/slip_{d:%Y%m%d}.pdf"
