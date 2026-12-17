from datetime import timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core import const
from src.models import TGOutbox
from src.repos.base import BaseRepo


class TgOutboxRepo(BaseRepo):
    def __init__(
        self,
        session: AsyncSession,
        *,
        max_attempts: int = const.TG_MESSAGE_MAX_ATTEMPTS,
    ) -> None:
        super().__init__(session)
        self._max_attempts = max_attempts

    async def create(self, chat_id: int, text: str) -> None:
        self._session.add(
            TGOutbox(
                chat_id=chat_id,
                text=text[: const.TG_MESSAGE_TEXT_MAX_LENGTH],
            )
        )

    async def get_for_send(self) -> TGOutbox | None:
        stmt = (
            select(TGOutbox)
            .where(
                TGOutbox.processed_at.is_(None),
                TGOutbox.attempts < self._max_attempts,
            )
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def mark_success(self, outbox: TGOutbox) -> None:
        outbox.processed_at = func.now()
        outbox.attempts += 1

    async def mark_failure(self, outbox: TGOutbox, reason: str) -> None:
        outbox.attempts += 1
        outbox.reason = reason

    async def delete_by_retention(self, retention_period: timedelta) -> None:
        stmt = delete(TGOutbox).where(
            TGOutbox.processed_at < func.now() - retention_period
        )
        await self._session.execute(stmt)
