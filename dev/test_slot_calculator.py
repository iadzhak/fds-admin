import asyncio
from datetime import date, datetime, time
from pprint import pprint

from dotenv import load_dotenv

load_dotenv()

from src.core import SessionLocal, settings, clock
from src.repos import ConfigRepo
from src.clients import GoogleCalendar
from src.services import SlotCalculator


async def main(color_id: int, on_date: date):
    configs = ConfigRepo(SessionLocal)
    calendar = GoogleCalendar(
        calendar_id=settings.calendar_id,
        user_creds=await configs.get_user_creds(),
        client_creds=settings.client_creds,
        on_creds_refreshed=configs.refresh_user_creds
    )
    events = await calendar.get_events(
        start=clock.to_local(datetime.combine(on_date, time.min)),
        end=clock.to_local(datetime.combine(on_date, time.max))
    )
    config = await configs.get()
    calculator = SlotCalculator(
        work_start=config.time_start,
        work_end=config.time_end,
        lesson_duration_minutes=config.lesson_duration,
        slot_step_minutes=15
    )
    result = calculator.get_day_ranked(events, 1)
    pprint(result)


if __name__ == '__main__':
    asyncio.run(main(
        color_id=int(input('color_id: ')),
        on_date=date.fromisoformat(input('on_date (leave blank for today): ') or date.today().isoformat()),
    ))
