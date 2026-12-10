import io
from datetime import date, datetime, timedelta

import xlsxwriter

from src.clients import GoogleCalendar
from src.core import clock
from src.repos import EventGroupRepo, TeacherRepo
from src.utils import aggregate_events


class ReportService:
    def __init__(
        self,
        calendar: GoogleCalendar,
        teachers: TeacherRepo,
        event_groups: EventGroupRepo,
    ) -> None:
        self._calendar = calendar
        self._teachers = teachers
        self._event_groups = event_groups

    async def make_report(self, start: date, end: date) -> bytes:
        time_min = datetime.combine(start, datetime.min.time())
        time_max = datetime.combine(end, datetime.max.time())
        time_min = clock.to_local(time_min)
        time_max = clock.to_local(time_max)
        events = await self._calendar.get_events(time_min, time_max)

        groups = await self._event_groups.all()

        teachers_map = {t.id: t.full_name for t in await self._teachers.all()}
        teachers_map[None] = "Студия"

        aggregated = aggregate_events(events, groups)

        output = io.BytesIO()
        names = {
            key: teachers_map.get(key, f"Преподаватель #{key}") for key in aggregated
        }
        with xlsxwriter.Workbook(output, {"in_memory": True}) as workbook:
            sheet = workbook.add_worksheet()
            caption = workbook.add_format({"bold": True, "font_size": 16})
            day_format = workbook.add_format({"bold": True, "font_size": 12})
            bold = workbook.add_format({"bold": True})
            row = 0
            for key in sorted(names, key=lambda key: (key is not None, names[key])):
                sheet.write_string(row, 0, names[key], caption)
                day_row = row + 2
                for index, (day, sections) in enumerate(
                    sorted(aggregated[key].items())
                ):
                    col = 2 * index
                    sheet.set_column(col, col, 40)
                    sheet.write_string(
                        day_row,
                        col,
                        f"{clock.WEEKDAYS[day.weekday()]} {day:%d.%m}",
                        day_format,
                    )
                    row = max(row, _write_day(sheet, day_row + 1, col, sections, bold))
                row += 2
        return output.getvalue()


def _write_day(sheet, row, col, sections, bold) -> int:
    for name in sorted(
        sections, key=lambda name: (name is not None, (name or "").casefold())
    ):
        if name is not None:
            sheet.write_string(row + 1, col, name, bold)
            row += 2
        for event in sections[name]:
            minutes = (event.end - event.start) // timedelta(minutes=1)
            details = f" ({minutes} мин)"
            if event.summary:
                details += f" {event.summary}"
            sheet.write_rich_string(row, col, bold, f"{event.start:%H:%M}", details)
            row += 1
    return row
