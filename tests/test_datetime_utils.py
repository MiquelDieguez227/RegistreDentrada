from datetime import UTC, date, datetime

from app.datetime_utils import format_local_datetime, format_local_time, local_today


def test_formats_utc_datetimes_as_madrid_local_time():
    value = datetime(2026, 5, 27, 13, 9)

    assert format_local_datetime(value, "Europe/Madrid") == "27/05/2026 15:09"
    assert format_local_time(value, "Europe/Madrid") == "15:09:00"


def test_local_today_uses_configured_timezone():
    value = datetime(2026, 12, 31, 23, 30, tzinfo=UTC)

    assert local_today("UTC", value) == date(2026, 12, 31)
    assert local_today("Europe/Madrid", value) == date(2027, 1, 1)
