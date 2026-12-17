from datetime import date, datetime, time, timedelta

from langchain.tools import ToolRuntime, tool
from pydantic import BaseModel, Field

from src.ai.booking.state import Context
from src.core import clock


class CreateBookingInput(BaseModel):
    teacher_id: int = Field(description='Teacher ID from the list.')
    on_date: date = Field(description='YYYY-MM-DD ISO format.')
    on_time: time = Field(description='HH:MM:SS ISO format.')
    amount: int = Field(description='Amount of the lessons.')


@tool(args_schema=CreateBookingInput)
async def create_booking(
    teacher_id: int,
    on_date: date,
    on_time: time,
    amount: int,
    runtime: ToolRuntime[Context],
):
    """Создать запись на урок.
    Returns:
       Строка «handoff» означает, что нужно вызвать администратора.
       True - запись успешно создана.
    """
    if amount not in {1, 2}:
        return 'handoff'

    config = await runtime.context.config.get()
    start = clock.to_local(datetime.combine(on_date, on_time))
    end = start + timedelta(minutes=config.lesson_duration) * amount

    calendar = runtime.context.calendar
    calculator = runtime.context.calculator

    events = await calendar.get_events(
        start.replace(hour=0, minute=0), start.replace(hour=23, minute=59)
    )
    slots = calculator.get_day_ranked(
        [e for e in events if e.colorId == teacher_id], amount
    )
    if start not in [s.datetime for s in slots]:
        return 'Это время уже занято. Запись не создана. Вызови get_available_slots и предложи свободное время.'

    await calendar.create_event(
        start=clock.to_local(start),
        end=clock.to_local(end),
        summary=runtime.context.student_name,
        description='AI booking',
        color_id=str(teacher_id),
    )

    return True
