from datetime import date, datetime, time

from langchain.tools import ToolRuntime, tool

from src.ai.booking.state import Context
from src.core import clock


@tool
async def get_available_slots(
    runtime: ToolRuntime[Context], teacher_id: int, on_date: date, amount: int
):
    """Получить свободные окна преподавателя на день.

    Args:
        teacher_id: Идентификатор преподавателя из списка.
        on_date: Дата поиска в формате YYYY-MM-DD, сегодня или позже.
        amount: Количество уроков для записи (1 или 2).

    Returns:
        Строка «handoff» означает, что нужно вызвать администратора.
        Иначе возвращается словарь со списками времени в формате HH:MM.
        «best» — предпочтительные окна для записи. Предложи их в первую очередь.
        «other» — остальные свободные окна. Если предпочтительные окна не подходят,
        предложи ближайшее к ним удобное клиенту окно из «other».
        Если оба списка пусты, спроси, какой другой день подойдёт клиенту.
    """
    if amount not in {1, 2}:
        return 'handoff'
    if teacher_id == 0:
        return 'handoff'
    teachers = await runtime.context.teachers.all()
    if on_date < clock.now().date() or teacher_id not in [t.id for t in teachers]:
        return 'handoff'

    calendar = runtime.context.calendar
    calculator = runtime.context.calculator

    events = await calendar.get_events(
        start=clock.to_local(datetime.combine(on_date, time.min)),
        end=clock.to_local(datetime.combine(on_date, time.max)),
    )
    slots = calculator.get_day_ranked(
        [e for e in events if e.colorId == teacher_id], amount
    )
    best = [s.datetime.strftime('%H:%M') for s in slots if s.rank == 1]
    other = [s.datetime.strftime('%H:%M') for s in slots if s.rank != 1]
    return {'best': best, 'other': other}
