from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.ai.booking.agent import delete_dialog_threads
from src.core import get_logger
from src.repos import ConfigRepo, DialogRepo, TgInboxRepo, TgOutboxRepo

logger = get_logger('retention')


class RetentionWorker:
    def __init__(self, session_maker: async_sessionmaker[AsyncSession]) -> None:
        self._session_maker = session_maker
        self.config = ConfigRepo(session_maker)

    async def run(self):
        conf = await self.config.get()
        retention_period = timedelta(days=conf.retention_period_days)
        async with self._session_maker() as session:
            inbox = TgInboxRepo(session)
            outbox = TgOutboxRepo(session)
            dialogs = DialogRepo(session)
            keys = await dialogs.list_for_retention(retention_period)
            await delete_dialog_threads(keys)
            await dialogs.delete_many(keys)
            await inbox.delete_by_retention(retention_period)
            await outbox.delete_by_retention(retention_period)
            await session.commit()
            logger.info('Произведена очистка по retention.')
