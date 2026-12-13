"""V5.3 -- the Streamlit side of core/i18n.py: reads the saved language and gives pages
`t()` (translate) and `year()` (A.D. or B.E.). Usage:

    from app_pages.components.i18n_ui import t, year
    st.caption(t("Reflects your last Save."))
    st.write(t("Bought {n} of {m} symbols", n=3, m=5))
"""

import cached_db
from core import i18n


def lang() -> str:
    return i18n.resolve_language(cached_db.cached_settings())


def t(text: str, **values) -> str:
    return i18n.translate(text, lang(), **values)


def year(y) -> str:
    return i18n.year_label(y, lang())


def month_year(when) -> str:
    return i18n.month_year(when, lang())


def tt(text, **values):
    """Text whose source is Thai (Tax pages). Thai mode: as written. English mode: looked up
    in core/i18n_en.py. {placeholders} in `text` are filled first."""
    if values:
        text = text.format(**values)
    return i18n.from_thai(text, lang())


def te(text, **values):
    """English-source text built as an f-string on a page: Thai mode matches the finished
    sentence against the {placeholder} templates in core/i18n_th.py."""
    if values:
        text = text.format(**values)
    return i18n.from_english(text, lang())


def tt_df(df, label_columns=()):
    """DataFrame copy with Thai column names (and the Thai text in `label_columns`) shown
    in the chosen language."""
    out = df.rename(columns=tt)
    for col in label_columns:
        col = tt(col)
        if col in out:
            out[col] = out[col].map(tt)
    return out


# ---------------------------------------------------------------------------
# `tst` -- drop-in for `st` on the Tax pages: the text of every st.title / caption /
# button / label / help ... goes through tt() first. Options of radio/selectbox are NOT
# touched (use format_func=tt there), nor are table column names (use tt_df / tt()).
# ---------------------------------------------------------------------------
import streamlit as _st  # noqa: E402

_FIRST_ARG_TEXT = {
    "title", "header", "subheader", "caption", "markdown", "write", "info", "warning", "error", "success",
    "text", "metric", "button", "form_submit_button", "download_button", "text_input", "number_input",
    "date_input", "selectbox", "radio", "text_area", "checkbox", "toggle", "expander", "popover",
    "file_uploader", "link_button", "slider", "multiselect", "segmented_control", "page_link", "spinner",
}
_TEXT_KWARGS = ("label", "help", "placeholder", "body")


def _translate_args(args, kwargs, tr=None):
    tr = tr or tt
    args = list(args)
    if args and isinstance(args[0], str):
        args[0] = tr(args[0])
    for key in _TEXT_KWARGS:
        if isinstance(kwargs.get(key), str):
            kwargs[key] = tr(kwargs[key])
    return args, kwargs


_CONTAINERS = {"container", "expander", "popover", "form", "empty", "status"}


class _TranslatingSt:
    """Wraps `st` (module) or any container/column object the same way. `translate` is tt()
    for Thai-source pages (Tax) or te() for English-source pages; `skip` lists st functions
    whose text stays English (metric labels, tab names -- the user's V5.3 decision)."""

    def __init__(self, obj=_st, translate=tt, skip=frozenset()):
        self._obj, self._tr, self._skip = obj, translate, skip

    def _wrap(self, obj):
        return _TranslatingSt(obj, self._tr, self._skip)

    def __enter__(self):
        return self._wrap(self._obj.__enter__())

    def __exit__(self, *exc):
        return self._obj.__exit__(*exc)

    def __getattr__(self, name):
        attr = getattr(self._obj, name)
        if name == "sidebar":
            return self._wrap(attr)
        if name == "tabs":
            keep = "tabs" in self._skip
            return lambda labels, *a, **k: [self._wrap(x) for x in attr(
                [x if keep or not isinstance(x, str) else self._tr(x) for x in labels], *a, **k)]
        if name == "columns":
            return lambda *a, **k: [self._wrap(x) for x in attr(*a, **k)]
        if name in _CONTAINERS and callable(attr):
            def make(*args, **kwargs):
                args, kwargs = _translate_args(args, kwargs, self._tr)
                return self._wrap(attr(*args, **kwargs))
            return make
        if name in _FIRST_ARG_TEXT and name not in self._skip and callable(attr):
            def wrapped(*args, **kwargs):
                args, kwargs = _translate_args(args, kwargs, self._tr)
                return attr(*args, **kwargs)
            return wrapped
        return attr


tst = _TranslatingSt()
# English-source pages: sentences/buttons/help are translated, metric labels and tab names stay English.
est = _TranslatingSt(translate=te, skip=frozenset({"metric", "tabs"}))
