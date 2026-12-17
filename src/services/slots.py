from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from typing import Literal

from src.clients import GoogleEvent
from src.core import clock


def ceil_to_minute(dt: datetime, minute_mod: int) -> datetime:
    minutes = dt.minute
    remainder = minutes % minute_mod
    if remainder == 0:
        return dt.replace(second=0, microsecond=0)
    extra = minute_mod - remainder
    return dt.replace(second=0, microsecond=0) + timedelta(minutes=extra)


def floor_to_minute(dt: datetime, minute_mod: int) -> datetime:
    minutes = dt.minute
    remainder = minutes % minute_mod
    if remainder == 0:
        return dt.replace(second=0, microsecond=0)
    extra = remainder
    return dt.replace(second=0, microsecond=0) - timedelta(minutes=extra)


def make_rank(
    n: int,
    best_rank: Literal['first', 'last', 'both'],
    func_rank: Callable[[int], float] = lambda x: round(1 / x, 2),
):
    match best_rank:
        case 'first':
            return [func_rank(i) for i in range(1, n + 1)]
        case 'last':
            return [func_rank(i) for i in range(n, 0, -1)]
        case 'both':
            mid = n // 2
            if n % 2 == 0:
                return [func_rank(i) for i in range(1, mid + 1)] + [
                    func_rank(i) for i in range(mid, 0, -1)
                ]
            else:
                return [func_rank(i) for i in range(1, mid + 1)] + [
                    func_rank(i) for i in range(mid + 1, 0, -1)
                ]


@dataclass(frozen=True)
class RankedSlot:
    """Свободный слот времени. Rank=1 - самый релевантный."""

    datetime: datetime
    rank: float


class SlotCalculator:
    def __init__(
        self,
        work_start: time,
        work_end: time,
        lesson_duration_minutes: int,
        slot_step_minutes: int,
    ) -> None:
        self.work_start = work_start
        self.work_end = work_end
        self.lesson_duration = timedelta(minutes=lesson_duration_minutes)
        self.slot_step_minutes = slot_step_minutes

    def _get_ranked_time(
        self,
        start: datetime,
        end: datetime,
        best_rank: Literal['first', 'last', 'both'],
    ) -> list[RankedSlot]:
        tmp = []
        current = start
        slot_step = timedelta(minutes=self.slot_step_minutes)
        while current <= end:
            tmp.append(current)
            current += slot_step
        ranks = make_rank(len(tmp), best_rank)
        return [
            RankedSlot(datetime=dt, rank=r) for dt, r in zip(tmp, ranks, strict=True)
        ]

    def get_day_ranked(
        self, events: list[GoogleEvent], lessons: int
    ) -> list[RankedSlot]:
        """Возвращает список свободных слотов на день с релевантностью.
        Используется день первого события, если передан список за несколько дней, остальные будут отброшены."""
        if not events:
            return []
        on_date = events[0].start.date()
        day_events = [(e.start, e.end) for e in events if e.start.date() == on_date]

        open_time = clock.to_local(datetime.combine(on_date, self.work_start))
        close_time = clock.to_local(datetime.combine(on_date, self.work_end))

        current = open_time
        intervals = []
        for ev_start, ev_end in day_events:
            if ev_start > current:
                intervals.append((current, ev_start))
            current = max(current, ev_end)
        if current < close_time:
            intervals.append((current, close_time))

        results = []
        lesson_time = self.lesson_duration * lessons
        for start, end in intervals:
            if start == open_time:
                best_rank = 'last'
            elif end == close_time:
                best_rank = 'first'
            else:
                best_rank = 'both'
            results.extend(
                self._get_ranked_time(
                    start=ceil_to_minute(start, self.slot_step_minutes),
                    end=floor_to_minute(end - lesson_time, self.slot_step_minutes),
                    best_rank=best_rank,
                )
            )

        return results
