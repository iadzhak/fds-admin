from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from src.core.conf import settings

WEEKDAYS = ('ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС')


def now() -> datetime:
    return datetime.now(tz=ZoneInfo(settings.tz_name))


def to_local(dt: datetime) -> datetime:
    return dt.replace(tzinfo=ZoneInfo(settings.tz_name))


def is_handoff(until: datetime | None) -> bool:
    return now() < until if until else False


def set_handoff(minutes: int) -> datetime:
    return now() + timedelta(minutes=minutes)
