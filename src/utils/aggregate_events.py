import re

from src.clients import GoogleEvent
from src.models import EventGroup


def aggregate_events(
    events: list[GoogleEvent], groups: list[EventGroup], null_id: str = "Студия"
) -> dict:
    """Агрегирует занятия по преподавателям -> дням -> группе уроков."""

    def _group(e: GoogleEvent) -> str | None:
        if not e.summary:
            return None
        for group in groups:
            if re.search(group.pattern, e.summary.lower()):
                return group.name
        return None

    result = {}
    for event in events:
        i = event.colorId
        d = event.start.date()
        g = _group(event)
        if event.colorId not in result:
            result[i] = {}
        if d not in result[i]:
            result[i][d] = {}
        if g not in result[i][d]:
            result[i][d][g] = []
        result[i][d][g].append(event)

    return result
