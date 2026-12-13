"""V5.0 -- parse KKP bank statement text (Save / FCD / Nern) into bank_movements rows.

Pure functions on already-extracted PDF text (pypdf ``extract_text``), so everything
here is unit-testable without PDFs. Two layouts exist:

* DEP002 (older monthly Save, Nern):  ``DD/MM/YYYY CODE amount balance BR CHANNEL``
  -- direction comes from the bank's transaction-code legend.
* KKP_STATEMENT (FCD, newer Save):    ``DD/MM/YYYY Description amount balance CHANNEL``
  -- direction comes from the description. Long descriptions wrap onto following
  lines (``Transfer-in Other`` / ``Bank`` / ``50,000.00 68,894.59 PROMPTPAY``).

Within one day the printed order does not always follow the running balance, so
direction is never inferred from balance differences unless the code is ambiguous.
Only account last-4 digits are ever kept.
"""

from __future__ import annotations

import re

_DATE = r"(\d\d/\d\d/\d{4})"
_NUM = r"(-?[\d,]+\.\d\d)"
_DATE_START = re.compile(r"^\d\d/\d\d/\d{4}\s")

DEP002_CREDIT = {"PPI", "INT", "CDP", "TRF", "XDP", "HQD", "CQD", "XDN"}
DEP002_DEBIT = {"XWD", "QWD", "XWN", "XWC", "CWC", "COM", "TAX", "RTC"}
DEP002_AMBIGUOUS = {"ADJ", "BAJ", "COR"}

_DEP002_LINE = re.compile(rf"^{_DATE} ([A-Z/]{{2,4}}) {_NUM} {_NUM} (\S+)(?: (\S+))?\s*$")
_DEP002_BF = re.compile(rf"^{_DATE} B/F {_NUM}(?: \S+)?\s*$")
_KKP_LINE = re.compile(rf"^{_DATE} (.+?) {_NUM} {_NUM} (\S+)\s*$")
_KKP_BF = re.compile(rf"^{_DATE} Balance Forward {_NUM}\s*$")
_KKP_AMOUNTS = re.compile(rf"^{_NUM} {_NUM} (\S+)\s*$")

_KKP_IN = ("transfer-in", "interest", "deposit")
_KKP_OUT = ("transfer-out", "withdraw", "fee", "tax", "payment")

TOLERANCE = 0.005


def _num(s: str) -> float:
    return float(s.replace(",", ""))


def _iso(d: str) -> str:
    dd, mm, yyyy = d.split("/")
    return f"{yyyy}-{mm}-{dd}"


def _norm_lines(text: str) -> list[str]:
    return [re.sub(r"[\xa0\s]+", " ", l).strip() for l in text.splitlines()]


def _last4(lines: list[str]) -> str | None:
    for l in lines:
        m = re.search(r"Account No\.?\s*[#xX*\d-]*?(\d{4})\b", l, re.I)
        if m:
            return m.group(1)
    return None


def detect_format(text: str) -> str:
    lines = _norm_lines(text)
    if any(_DEP002_BF.match(l) for l in lines):
        return "dep002"
    if any(_KKP_BF.match(l) for l in lines):
        return "kkp"
    raise ValueError("unknown statement layout")


def _kkp_direction(desc: str) -> str | None:
    d = desc.lower()
    if d.startswith(_KKP_IN):
        return "in"
    if d.startswith(_KKP_OUT):
        return "out"
    return None


def parse_dep002_text(text: str) -> dict:
    lines = _norm_lines(text)
    out = _empty("dep002", "THB", _last4(lines))
    prev_balance = None
    for l in lines:
        m = _DEP002_BF.match(l)
        if m:
            if out["opening"] is None:
                out["opening"] = _num(m.group(2))
                out["period_start"] = _iso(m.group(1))
            prev_balance = _num(m.group(2))
            continue
        m = _DEP002_LINE.match(l)
        if not m:
            if _DATE_START.match(l):
                out["unparsed"].append(l)
            continue
        date, code, amt, bal, _branch, channel = m.groups()
        amount, balance = _num(amt), _num(bal)
        if code in DEP002_CREDIT:
            direction = "in"
        elif code in DEP002_DEBIT:
            direction = "out"
        elif prev_balance is not None and abs(prev_balance + amount - balance) < TOLERANCE:
            direction = "in"
        elif prev_balance is not None and abs(prev_balance - amount - balance) < TOLERANCE:
            direction = "out"
        else:
            out["unparsed"].append(l)
            continue
        out["rows"].append(_row(date, direction, amount, balance, code, None, channel))
        prev_balance = balance
    m = next((re.search(rf"BALANCE AVAILABLE {_NUM}", l) for l in lines if "BALANCE AVAILABLE" in l), None)
    out["closing"] = _num(m.group(1)) if m else None
    return _finish(out)


def parse_kkp_statement_text(text: str) -> dict:
    lines = _norm_lines(text)
    currency = next((m.group(1) for l in lines if (m := re.search(r"Currency ([A-Z]{3})\b", l))), None)
    out = _empty("kkp", currency, _last4(lines))
    for l in lines:
        m = re.search(rf"Period {_DATE} - {_DATE}", l)
        if m:
            out["period_start"], out["period_end"] = _iso(m.group(1)), _iso(m.group(2))
        m = re.search(rf"Outstanding Balance {_NUM}", l)
        if m and out["closing"] is None:
            out["closing"] = _num(m.group(1))

    pending = None  # (date, [description parts]) for a wrapped line
    for l in lines:
        if pending is not None and not _DATE_START.match(l):
            m = _KKP_AMOUNTS.match(l)
            if m:
                _kkp_add(out, pending[0], " ".join(pending[1]), *m.groups(), raw=l)
                pending = None
            elif l:
                pending[1].append(l)
            continue
        if pending is not None:
            out["unparsed"].append(f"{pending[0]} {' '.join(pending[1])}")
            pending = None
        m = _KKP_BF.match(l)
        if m:
            if out["opening"] is None:
                out["opening"] = _num(m.group(2))
            continue
        m = _KKP_LINE.match(l)
        if m:
            _kkp_add(out, m.group(1), m.group(2), m.group(3), m.group(4), m.group(5), raw=l)
        elif _DATE_START.match(l):
            date, rest = l.split(" ", 1)
            pending = (date, [rest])
    if pending is not None:
        out["unparsed"].append(f"{pending[0]} {' '.join(pending[1])}")
    return _finish(out)


def _kkp_add(out, date, desc, amt, bal, channel, raw):
    direction = _kkp_direction(desc)
    if direction is None:
        out["unparsed"].append(raw)
        return
    out["rows"].append(_row(date, direction, _num(amt), _num(bal), None, desc, channel))


def parse_statement_text(text: str) -> dict:
    fmt = detect_format(text)
    return parse_dep002_text(text) if fmt == "dep002" else parse_kkp_statement_text(text)


def _empty(fmt, currency, last4):
    return {"format": fmt, "currency": currency, "account_last4": last4,
            "period_start": None, "period_end": None, "opening": None, "closing": None,
            "rows": [], "unparsed": [], "check_ok": False, "check_diff": None}


def _row(date, direction, amount, balance, code, description, channel):
    return {"trade_date": _iso(date), "direction": direction, "amount": amount,
            "balance": balance, "code": code, "description": description, "channel": channel}


def _finish(out: dict) -> dict:
    rows = out["rows"]
    if rows and out["period_end"] is None:
        out["period_end"] = max(r["trade_date"] for r in rows)
    if out["opening"] is not None and out["closing"] is not None:
        net = sum(r["amount"] if r["direction"] == "in" else -r["amount"] for r in rows)
        diff = round(out["opening"] + net - out["closing"], 2)
        out["check_diff"] = diff
        out["check_ok"] = abs(diff) < TOLERANCE and not out["unparsed"]
    return out


def to_bank_movement_rows(parsed: dict, account: str, evidence_path: str | None) -> list[dict]:
    """Attach account identity + a file-independent external_id."""
    last4 = parsed["account_last4"]
    result = []
    for r in parsed["rows"]:
        ext = f"{account}|{last4}|{r['trade_date']}|{r['direction']}|{r['amount']:.2f}|{r['balance']:.2f}"
        result.append({**r, "account": account, "account_last4": last4,
                       "currency": parsed["currency"], "external_id": ext,
                       "evidence_path": evidence_path, "source": "pdf"})
    return result
