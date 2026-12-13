"""V5.0 -- small shared display helpers for the three Tax pages (colours match mockup v2)."""

import html

import streamlit as st

STATUS_COLORS = {  # status -> (background, text)
    "principal": ("#E3EEFB", "#123E75"),
    "taxable": ("#FFF3D6", "#7A4A00"),
    "exempt": ("#E9ECEF", "#343A40"),
    "review": ("#FDECEA", "#8C1D18"),
    "loss": ("#F3E8FD", "#4A1D7A"),
}

DISCLAIMER = "เครื่องมือช่วยจัดเตรียมข้อมูล ไม่ใช่คำแนะนำภาษี — ควรให้ผู้เชี่ยวชาญตรวจก่อนยื่นจริง"


def usd(v) -> str:
    """Escaped $ so Streamlit markdown never pairs two amounts into a math span."""
    return f"\\${v:,.2f}" if v >= 0 else f"−\\${-v:,.2f}"


def badge(status: str, label: str) -> str:
    bg, fg = STATUS_COLORS.get(status, ("#eee", "#333"))
    return (f"<span style='background:{bg};color:{fg};padding:1px 8px;border-radius:10px;"
            f"font-size:0.8em;font-weight:600'>{html.escape(label)}</span>")


def status_bar(parts: list[tuple[str, str, float]]):
    """Stacked horizontal bar: [(status, label, amount)]."""
    total = sum(max(a, 0) for _, _, a in parts) or 1.0
    segs, legend = [], []
    for status, label, amount in parts:
        if amount <= 0:
            continue
        bg, fg = STATUS_COLORS[status]
        pct = amount / total * 100
        segs.append(f"<div style='width:{pct:.2f}%;background:{bg};border-right:1px solid #fff'></div>")
        legend.append(f"<span style='margin-right:16px'>{badge(status, label)} "
                      f"&#36;{amount:,.2f} ({pct:.1f}%)</span>")
    st.markdown(
        "<div style='display:flex;height:18px;border-radius:6px;overflow:hidden;border:1px solid #ddd'>"
        + "".join(segs) + "</div><div style='margin-top:6px;font-size:0.9em'>" + "".join(legend) + "</div>",
        unsafe_allow_html=True,
    )


def page_link(page_file: str, url_path: str, label: str):
    """st.page_link resolves page files relative to the entry script, so it only works
    from dashboard_app.py; the e2e harness (e2e/tax_harness.py) gets a plain link to the
    same url_path instead."""
    from streamlit.errors import StreamlitPageNotFoundError

    try:
        st.page_link(page_file, label=label)
    except StreamlitPageNotFoundError:
        st.markdown(f"[{label}](/{url_path})")


def copy_link(rel_path, caption: str | None = None):
    """Dropbox web link for an evidence path: a copy box (st.code has a copy button)
    plus a clickable link. Nothing when the path is empty."""
    from core.tax_view import dropbox_url

    url = dropbox_url(rel_path)
    if not url:
        return
    if caption:
        st.caption(caption)
    st.code(url, language=None)
    st.markdown(f"[เปิดใน Dropbox ↗]({url})")
