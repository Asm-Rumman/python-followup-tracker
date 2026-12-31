from datetime import date

import pytest

from followup import dates


def test_parse_iso():
    assert dates.parse_date("2027-01-05") == date(2027, 1, 5)


def test_parse_day_first():
    assert dates.parse_date("05/01/2027") == date(2027, 1, 5)


def test_parse_strips_spaces():
    assert dates.parse_date("  2027-01-05 ") == date(2027, 1, 5)


@pytest.mark.parametrize("bad", ["", "2027-13-01", "tomorrow", "31/02/2027"])
def test_parse_rejects_bad_input(bad):
    with pytest.raises(dates.DateError):
        dates.parse_date(bad)


def test_today_uses_env(monkeypatch):
    monkeypatch.setenv("FOLLOWUP_TODAY", "2027-02-01")
    assert dates.today() == date(2027, 2, 1)


def test_add_days():
    assert dates.add_days(date(2027, 1, 30), 3) == date(2027, 2, 2)
