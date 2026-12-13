from telethon import TelegramClient, events

from src.clients.telegram.handlers import incoming
from src.core import settings


def create_telegram_client() -> TelegramClient:
    session_path = settings.tg_session_path
    session_path.parent.mkdir(parents=True, exist_ok=True)

    client = TelegramClient(
        session=str(session_path),
        api_id=settings.tg_api_id,
        api_hash=settings.tg_api_hash,
        catch_up=True,
    )

    client.add_event_handler(incoming, events.NewMessage(incoming=True))

    return client
