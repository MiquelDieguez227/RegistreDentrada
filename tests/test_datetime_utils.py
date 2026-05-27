from datetime import datetime

from app.datetime_utils import format_local_datetime, format_local_time


def test_formats_utc_datetimes_as_madrid_local_time():
    value = datetime(2026, 5, 27, 13, 9)

    assert format_local_datetime(value, "Europe/Madrid") == "27/05/2026 15:09"
    assert format_local_time(value, "Europe/Madrid") == "15:09:00"
