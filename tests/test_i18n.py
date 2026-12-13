import pytest

from core import i18n
from core.i18n_th import TH_TEXT


def test_english_is_the_default():
    assert i18n.resolve_language({}) == "en"
    assert i18n.resolve_language({"language": "fr"}) == "en"
    assert i18n.resolve_language({"language": "th"}) == "th"


def test_translation_falls_back_to_english_when_missing():
    assert i18n.translate("Never translated sentence", "th") == "Never translated sentence"
    assert i18n.translate("Language", "en") == "Language"
    assert i18n.translate("Language", "th") == "ภาษา"


def test_placeholders_are_filled_in_both_languages():
    assert i18n.translate("Example year: {year}", "en", year=2025) == "Example year: 2025"
    assert i18n.translate("Example year: {year}", "th", year=2568) == "ตัวอย่างปี: 2568"


def test_thai_years_are_buddhist_era():
    assert i18n.be_year(2025) == 2568
    assert i18n.year_label(2025, "th") == "2568"
    assert i18n.year_label(2025, "en") == "2025"
    assert i18n.year_label("2026", "th") == "2569"


@pytest.mark.parametrize("english,thai", list(TH_TEXT.items()))
def test_every_thai_text_keeps_the_english_placeholders(english, thai):
    """A missing/renamed {name} would raise KeyError on the page, only in Thai."""
    assert i18n.placeholders(thai) == i18n.placeholders(english)
    assert thai.strip() and thai != english


# ---- Thai-source text (Tax pages): core/i18n_en.py ------------------------------------
from core.i18n_en import EN_TEXT  # noqa: E402


@pytest.mark.parametrize("thai,english", list(EN_TEXT.items()))
def test_every_english_text_keeps_the_thai_placeholders(thai, english):
    dropped = i18n.placeholders(thai) - i18n.placeholders(english)
    assert i18n.placeholders(english) <= i18n.placeholders(thai)
    assert all(name.startswith("be") for name in dropped)  # only a B.E. year may be left out
    assert english.strip()


def test_thai_source_text_is_untouched_in_thai():
    assert i18n.from_thai("เงินต้น", "th") == "เงินต้น"


def test_thai_source_text_is_translated_in_english():
    assert i18n.from_thai("เงินต้น", "en") == "Principal"
    assert i18n.from_thai("ไม่มีข้อความนี้ในพจนานุกรม", "en") == "ไม่มีข้อความนี้ในพจนานุกรม"
    assert i18n.from_thai("plain English", "en") == "plain English"


def test_sentence_with_numbers_matches_its_template():
    assert i18n.from_thai("บันทึกแล้ว (#12) — ตัดยอด 3 ก้อน", "en") == "Saved (#12) — allocated from 3 pools"


def test_buddhist_year_placeholder_becomes_ad_in_english():
    out = i18n.from_thai("ปีภาษี 2567 (2024)", "en")
    assert out == "Tax year 2024"


def test_labels_inside_a_sentence_are_translated_too():
    assert i18n.from_thai("เงินได้ 40(4)(ข) -- เงินปันผลต่างประเทศ (ยอดก่อนหักภาษี)", "en") \
        == "Income 40(4)(ข) -- Foreign dividends (before tax)"


def test_phrases_are_replaced_when_no_template_matches():
    assert i18n.from_thai("เงินต้น $100.00 · ต้องยื่นเมื่อโอน $5.00", "en") \
        == "Principal $100.00 · To declare when remitted $5.00"


# ---- English-source text built as f-strings on a page: from_english() ------------------
def test_english_sentence_with_numbers_matches_a_thai_template():
    assert i18n.from_english("Data last refreshed: 13/12/2026 (3 hours ago)", "th") == "ข้อมูลรีเฟรชล่าสุด: 13/12/2026 (3 ชั่วโมงที่แล้ว)"


def test_english_source_is_unchanged_in_english_or_when_unknown():
    assert i18n.from_english("Data last refreshed: 1 (now)", "en") == "Data last refreshed: 1 (now)"
    assert i18n.from_english("A sentence nobody translated", "th") == "A sentence nobody translated"


def test_a_caption_joined_with_dots_is_translated_piece_by_piece():
    out = i18n.from_english("Dividend: sector targets at **100.0 / 100%** · Growth: sector targets at **86.0 / 100%**", "th")
    assert out.count("เป้าหมาย sector รวม") == 2
