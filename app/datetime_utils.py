from datetime import UTC, datetime
from zoneinfo import ZoneInfo


DEFAULT_TIMEZONE = "Europe/Madrid"


def as_local_datetime(value, timezone_name=DEFAULT_TIMEZONE):
    if value is None:
        return None

    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)

    return value.astimezone(ZoneInfo(timezone_name))


def local_today(timezone_name=DEFAULT_TIMEZONE, now=None):
    if now is None:
        now = datetime.now(UTC)

    return as_local_datetime(now, timezone_name).date()


def format_local_datetime(value, timezone_name=DEFAULT_TIMEZONE):
    local_value = as_local_datetime(value, timezone_name)
    if local_value is None:
        return ""

    return local_value.strftime("%d/%m/%Y %H:%M")


def format_local_time(value, timezone_name=DEFAULT_TIMEZONE):
    local_value = as_local_datetime(value, timezone_name)
    if local_value is None:
        return ""

    return local_value.strftime("%H:%M:%S")
