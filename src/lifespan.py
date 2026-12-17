import asyncio
from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI

from src.clients.telegram.client import create_telegram_client
from src.core import SessionLocal, get_logger, settings
from src.repos import ConfigRepo
from src.workers import RetentionWorker, run_outbox_worker

logger = get_logger('telegram')


async def setup_config():
    """Установка настроек в репозитории."""
    config_repo = ConfigRepo(SessionLocal)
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
    outbox_task = asyncio.create_task(run_outbox_worker(app))
    retention = RetentionWorker(SessionLocal)
    scheduler = AsyncIOScheduler(timezone=settings.tz_name)
    scheduler.add_job(
        retention.run, trigger='cron', hour=3, minute=0, misfire_grace_time=3600
    )
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)
    outbox_task.cancel()
    try:
        await outbox_task
    except asyncio.CancelledError:
        pass
    await app.state.telegram_client.disconnect()
