"""V5.3 -- English / Thai text for the whole app.

English is the source text AND the default: code writes t("Some English text") and
this module looks the sentence up in the Thai table (core/i18n_th.py). Not found (a page
nobody translated yet) -> the English text itself, so an untranslated page still works.

Scope chosen by the user: sentences, buttons, captions, help and error messages are
translated; menu names and table headers stay English. Thai shows years as B.E. (2568),
English as A.D. (2025). Finance words the user already says in English (Dividend,
Rebalance, P/L ...) are kept as-is inside Thai sentences.

Pure module (no Streamlit); the app reads the chosen language from the app_settings table
(key "language") through app_pages/components/i18n_ui.py.
"""

from __future__ import annotations

import re

from core.i18n_th import TH_TEXT

LANG_KEY = "language"
EN, TH = "en", "th"
LANGUAGES = {EN: "English", TH: "ไทย"}
THAI_YEAR_OFFSET = 543

_PLACEHOLDER = re.compile(r"{(\w+)}")


def resolve_language(settings: dict) -> str:
    """The saved language, English when nothing valid is saved."""
    value = settings.get(LANG_KEY)
    return value if value in LANGUAGES else EN


def placeholders(text: str) -> set[str]:
    return set(_PLACEHOLDER.findall(text))


def translate(text: str, lang: str = EN, **values) -> str:
    """`text` in `lang`; {name} placeholders are filled from `values` (same names in both
    languages, so word order can differ). Falls back to the English text."""
    out = TH_TEXT.get(text, text) if lang == TH else text
    return out.format(**values) if values else out


def be_year(year) -> int:
    """Buddhist Era year: 2025 -> 2568."""
    return int(year) + THAI_YEAR_OFFSET


def year_label(year, lang: str = EN) -> str:
    """'2568' in Thai, '2025' in English."""
    return str(be_year(year)) if lang == TH else str(int(year))


_THAI_MONTHS = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
_EN_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def month_year(when, lang: str = EN) -> str:
    """'Jan 2023' in English, 'ม.ค. 2566' in Thai (B.E.). `when` has .month and .year."""
    if lang == TH:
        return f"{_THAI_MONTHS[when.month - 1]} {be_year(when.year)}"
    return f"{_EN_MONTHS[when.month - 1]} {when.year}"


# ---------------------------------------------------------------------------
# Thai-source text (the Tax pages and core/tax_*.py were written in Thai first).
# from_thai() shows such text as-is in Thai and, in English, looks it up in
# core/i18n_en.py (Thai -> English). Order tried: exact text, a {placeholder} template
# matched against the finished sentence, then known Thai phrases replaced one by one.
# ---------------------------------------------------------------------------
from functools import lru_cache  # noqa: E402

from core.i18n_en import EN_TEXT  # noqa: E402


def _compile(table):
    out = []
    for source, target in table.items():
        if "{" not in source:
            continue
        parts = re.split(r"{(\w+)}", source)  # literal, name, literal, name, ...
        regex = "".join(re.escape(p) if i % 2 == 0 else f"(?P<{p}>.+?)" for i, p in enumerate(parts))
        out.append((len(source.replace("{", "")), re.compile(f"^{regex}$", re.S), target))
    return [(rx, tg) for _, rx, tg in sorted(out, key=lambda x: -x[0])]


@lru_cache(maxsize=1)
def _th_templates():
    return _compile(TH_TEXT)


def from_english(text, lang: str = EN) -> str:
    """English-source text that was f-string built on a page (so no {placeholders} were
    passed to translate()): Thai mode looks the finished sentence up in TH_TEXT, exact first,
    then as a {placeholder} template. English mode returns it unchanged."""
    if lang != TH or not isinstance(text, str):
        return text
    if text in TH_TEXT:
        return TH_TEXT[text]
    if " · " in text:  # a caption joined from several translatable pieces
        parts = text.split(" · ")
        done = [from_english(p, lang) for p in parts]
        if done != parts:
            return " · ".join(done)
    for rx, thai in _th_templates():
        m = rx.match(text)
        if m:
            return thai.format(**{k: from_english(v, lang) for k, v in m.groupdict().items()})
    return text


@lru_cache(maxsize=1)
def _en_templates():
    out = []
    for thai, english in EN_TEXT.items():
        if "{" not in thai:
            continue
        parts = re.split(r"{(\w+)}", thai)  # literal, name, literal, name, ...
        regex = "".join(re.escape(p) if i % 2 == 0 else f"(?P<{p}>.+?)" for i, p in enumerate(parts))
        out.append((len(thai.replace("{", "")), re.compile(f"^{regex}$", re.S), english))
    return [(rx, en) for _, rx, en in sorted(out, key=lambda x: -x[0])]


@lru_cache(maxsize=1)
def _en_phrases():
    return sorted((k for k in EN_TEXT if "{" not in k and len(k) >= 3), key=len, reverse=True)


def from_thai(text, lang: str = EN) -> str:
    if lang == TH or not isinstance(text, str) or not re.search(r"[ก-ฺเ-๛]", text):
        return text
    if text in EN_TEXT:
        return EN_TEXT[text]
    for rx, english in _en_templates():
        m = rx.match(text)
        if m:
            values = {k: (str(int(v) - THAI_YEAR_OFFSET) if k.startswith("be") and v.isdigit() else from_thai(v, lang))
                      for k, v in m.groupdict().items()}
            return english.format(**values)
    for phrase in _en_phrases():
        if phrase in text:
            text = text.replace(phrase, EN_TEXT[phrase])
    return text
