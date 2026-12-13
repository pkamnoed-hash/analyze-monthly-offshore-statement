import sqlite3

from core import db, thb


def test_live_rate_is_the_default():
    assert thb.resolve_rate({}, 33.52) == (33.52, "live")


def test_fixed_rate_wins_when_chosen():
    s = {thb.MODE_KEY: "fixed", thb.FIXED_KEY: "32.5"}
    assert thb.resolve_rate(s, 33.52) == (32.5, "fixed")


def test_fixed_mode_without_a_valid_rate_falls_back_to_live():
    for bad in (None, "", "abc", "0", "-1"):
        s = {thb.MODE_KEY: "fixed", thb.FIXED_KEY: bad}
        assert thb.resolve_rate(s, 33.52) == (33.52, "live")


def test_no_live_quote_uses_the_default():
    assert thb.resolve_rate({}, None) == (thb.DEFAULT_RATE, "default")


def test_formatting():
    assert thb.usd_thb(1234.56, 33.52) == "$1,234.56 (฿41,382)"
    assert thb.usd_thb(-240.15, 33.52) == "−$240.15 (−฿8,050)"
    assert thb.baht(0, 33) == "฿0"


def test_settings_round_trip():
    conn = sqlite3.connect(":memory:")
    db.init_db(conn=conn)
    assert db.fetch_settings(conn=conn) == {}
    db.set_setting(thb.MODE_KEY, "fixed", conn=conn)
    db.set_setting(thb.FIXED_KEY, 32.5, conn=conn)
    db.set_setting(thb.FIXED_KEY, 33.1, conn=conn)
    assert db.fetch_settings(conn=conn) == {thb.MODE_KEY: "fixed", thb.FIXED_KEY: "33.1"}
    db.set_setting(thb.MODE_KEY, None, conn=conn)
    assert db.fetch_settings(conn=conn) == {thb.FIXED_KEY: "33.1"}
