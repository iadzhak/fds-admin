from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.clients.telegram.client import create_telegram_client
from src.core import SessionLocal, get_logger
from src.repos import ConfigRepo

logger = get_logger('telegram')


async def setup_config():
    """Установка настроек в репозитории."""
    async with SessionLocal() as s:
        config_repo = ConfigRepo(s)
        await config_repo.get()


async def setup_telegram_client(app: FastAPI) -> None:
    """Установка телеграм клиента."""
    telegram_client = create_telegram_client()
    app.state.telegram_client = telegram_client
    await telegram_client.connect()
    if await telegram_client.is_user_authorized():
        me = await telegram_client.get_me()
        logger.info('Telegram подключен. ID аккаунта: %s', me.id)
    else:
        logger.warning('Telegram не подключен.')


@asynccontextmanager
async def lifespan(app: FastAPI):
    await setup_config()
    await setup_telegram_client(app)
    yield
    await app.state.telegram_client.disconnect()
