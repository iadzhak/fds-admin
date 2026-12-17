import asyncio
from datetime import date, datetime, time

from dotenv import load_dotenv
from tqdm import tqdm

load_dotenv()

from src.clients import GoogleCalendar
from src.core import SessionLocal, settings, clock
from src.repos import ConfigRepo


async def main(id_from: str, id_to: str, date_from: date, date_to: date):
    print(f'Копирую из {id_from} в {id_to} начиная с {date_from} по {date_to}.')
    #
    # calendar_to = GoogleCalendar()
    datetime_from = clock.to_local(datetime.combine(date_from, time.min))
    datetime_to = clock.to_local(datetime.combine(date_to, time.max))
    config = ConfigRepo(SessionLocal)
    async with SessionLocal() as session:
        calendar_from = GoogleCalendar(
            calendar_id=id_from,
            user_creds=await config.get_user_creds(),
            client_creds=settings.client_creds,
            on_creds_refreshed=config.refresh_user_creds
        )
        calendar_to = GoogleCalendar(
            calendar_id=id_to,
            user_creds=await config.get_user_creds(),
            client_creds=settings.client_creds,
            on_creds_refreshed=config.refresh_user_creds
        )
        events = await calendar_from.get_events(datetime_from, datetime_to)
        for e in tqdm(events):
            await calendar_to.create_event(
                start=e.start,
                end=e.end,
                summary=e.summary or '',
                description=e.description,
                color_id=str(e.colorId) if e.colorId else None,
            )
        print('Завершено.')


if __name__ == '__main__':
    asyncio.run(main(
        id_from=input('calendar id from: '),
        id_to=input('calendar id to: '),
        date_from=date.fromisoformat(input('date from: ')),
        date_to=date.fromisoformat(input('date to: '))
    ))
