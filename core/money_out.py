"""V5.0 B7 -- money out of Alpaca (remitted to Thailand / spent on the Nern card) and
which source lots each dollar is taken from.

Pure functions over the lots frame (core/tax_ledger.build_source_lots) and the
allocations frame (money_out_id, lot_id, amount_usd). Remaining per lot is always
computed (lot amount - allocations), never stored, so deleting a money-out row
automatically returns its amount to the lots.

Rules for a valid allocation:
* only allocatable lots (positive principal / income; never a loss);
* a lot cannot be used before it arose (lot date <= money-out date);
* never more than a lot's remaining amount (no over-cut, no double-cut);
* the allocations of one money-out add up to its amount.
Years already filed (V5.1 Tax Year) are locked: no delete / edit.
"""

from __future__ import annotations

import pandas as pd

TOL = 0.005
RULES = ("principal", "profit", "manual")
PROVEN = ("bank_linked", "user:principal")


def remaining(lots: pd.DataFrame, allocations: pd.DataFrame, exclude_money_out_id=None) -> pd.Series:
    """Remaining USD per lot_id (allocatable lots only)."""
    usable = lots[lots["allocatable"]].set_index("lot_id")["amount_usd"].astype(float)
    if allocations is None or allocations.empty:
        return usable
    a = allocations
    if exclude_money_out_id is not None:
        a = a[a["money_out_id"] != exclude_money_out_id]
    used = a.groupby("lot_id")["amount_usd"].sum()
    return (usable - used.reindex(usable.index).fillna(0.0)).round(6)


def _is_proven(evidence) -> bool:
    return isinstance(evidence, str) and evidence.startswith(PROVEN)


def suggest_allocation(lots, allocations, amount_usd: float, out_date, rule: str = "principal") -> dict:
    """Proposal the user can accept or edit.
    principal: proven principal (oldest first) -> income that arose before 2024 (not
               taxable on remittance) -> other income, oldest first.
    profit:    income oldest first (pre-2024 naturally first) -> proven principal.
    Unproven principal is never proposed automatically (a reviewer would treat it as
    income); the user can still pick it manually.
    Returns {"allocations": [{"lot_id", "amount_usd"}], "shortfall": usd, "taxable_usd": usd}."""
    if rule not in ("principal", "profit"):
        raise ValueError(f"no automatic proposal for rule {rule!r}")
    out_date = pd.Timestamp(out_date)
    rem = remaining(lots, allocations)
    cand = lots[lots["allocatable"] & (lots["date"] <= out_date)].copy()
    cand["rem"] = cand["lot_id"].map(rem).fillna(0.0)
    cand = cand[cand["rem"] > TOL]
    is_principal = cand["kind"] == "principal"
    proven = is_principal & cand["evidence"].map(_is_proven)
    income = ~is_principal
    if rule == "principal":
        groups = [cand[proven], cand[income & cand["arose_before_2024"]], cand[income & ~cand["arose_before_2024"]]]
    else:
        groups = [cand[income], cand[proven]]

    left, picks, taxable = round(float(amount_usd), 6), [], 0.0
    for g in groups:
        for _, lot in g.sort_values(["date", "lot_id"]).iterrows():
            if left <= TOL:
                break
            take = round(min(left, lot["rem"]), 2)
            if take <= 0:
                continue
            picks.append({"lot_id": lot["lot_id"], "amount_usd": take})
            taxable += take if lot["taxable_on_remit"] else 0.0
            left = round(left - take, 6)
    return {"allocations": picks, "shortfall": round(max(left, 0.0), 2), "taxable_usd": round(taxable, 2)}


def validate_allocation(lots, allocations, picks: list[dict], amount_usd: float, out_date,
                        money_out_id=None) -> list[str]:
    """Errors (empty list = OK). `allocations` = everything already stored; pass
    `money_out_id` when editing so that row's own old allocations don't count."""
    errors = []
    out_date = pd.Timestamp(out_date)
    by_id = lots.set_index("lot_id")
    rem = remaining(lots, allocations, exclude_money_out_id=money_out_id)
    seen = {}
    for p in picks:
        lot_id, amt = p["lot_id"], float(p["amount_usd"])
        if amt <= 0:
            errors.append(f"{lot_id}: amount must be positive")
            continue
        if lot_id not in by_id.index:
            errors.append(f"{lot_id}: no such lot")
            continue
        lot = by_id.loc[lot_id]
        if not lot["allocatable"]:
            errors.append(f"{lot_id}: a {lot['kind']} lot cannot be used")
            continue
        if pd.Timestamp(lot["date"]) > out_date:
            errors.append(f"{lot_id}: arose {pd.Timestamp(lot['date']).date()}, after the money left")
        seen[lot_id] = seen.get(lot_id, 0.0) + amt
    for lot_id, amt in seen.items():
        if lot_id in rem.index and amt > rem[lot_id] + TOL:
            errors.append(f"{lot_id}: only ${rem[lot_id]:,.2f} left, asked ${amt:,.2f}")
    total = sum(float(p["amount_usd"]) for p in picks)
    if abs(total - float(amount_usd)) > TOL:
        errors.append(f"allocated ${total:,.2f} but the money out is ${float(amount_usd):,.2f}")
    return errors


def allocation_summary(lots, picks: list[dict], fx_rate: float | None) -> dict:
    """USD by kind, taxable USD, and taxable THB at the money-out date's rate."""
    by_id = lots.set_index("lot_id")
    by_kind, taxable = {}, 0.0
    for p in picks:
        lot = by_id.loc[p["lot_id"]]
        by_kind[lot["kind"]] = round(by_kind.get(lot["kind"], 0.0) + float(p["amount_usd"]), 2)
        if lot["taxable_on_remit"]:
            taxable += float(p["amount_usd"])
    return {"by_kind": by_kind, "taxable_usd": round(taxable, 2),
            "taxable_thb": None if fx_rate is None else round(taxable * fx_rate, 2)}
