from datetime import datetime
from zoneinfo import ZoneInfo

from src.core.conf import settings

WEEKDAYS = ("ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС")


def now() -> datetime:
    return datetime.now(tz=ZoneInfo(settings.tz_name))


def to_local(dt: datetime) -> datetime:
    return dt.replace(tzinfo=ZoneInfo(settings.tz_name))
