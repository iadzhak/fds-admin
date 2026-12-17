from datetime import timedelta

from sqlalchemy import BigInteger, cast, delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.core import const
from src.models import TGInbox
from src.repos.base import BaseRepo


class TgInboxRepo(BaseRepo):
    def __init__(
        self,
        session: AsyncSession,
        *,
        max_attempts: int = const.TG_MESSAGE_MAX_ATTEMPTS,
    ) -> None:
        super().__init__(session)
        self._max_attempts = max_attempts

    async def create(self, chat_id: int, message_id: int, text: str) -> None:
        stmt = (
            insert(TGInbox)
            .values(
                chat_id=chat_id,
                message_id=message_id,
                text=text[: const.TG_MESSAGE_TEXT_MAX_LENGTH],
            )
            .on_conflict_do_nothing()
        )
        await self._session.execute(stmt)

    async def get_chat_id(
        self, debounce: timedelta = timedelta(seconds=const.TG_DEBOUNCE_SECONDS)
    ) -> int | None:
        """Захватить готовый чат до завершения транзакции вызывающего кода."""
        last_created_at = func.max(TGInbox.created_at)
        ready_chats = (
            select(TGInbox.chat_id)
            .where(
                TGInbox.processed_at.is_(None), TGInbox.attempts < self._max_attempts
            )
            .group_by(TGInbox.chat_id)
            .having(last_created_at < func.now() - debounce)
        )
        candidates = await self._session.scalars(
            ready_chats.order_by(last_created_at, TGInbox.chat_id)
        )
        for chat_id in candidates:
            lock = func.pg_try_advisory_xact_lock(cast(chat_id, BigInteger))
            if await self._session.scalar(select(lock)):
                # После выбора кандидатов другой воркер мог обработать сообщения.
                ready_id = await self._session.scalar(
                    ready_chats.where(TGInbox.chat_id == chat_id)
                )
                if ready_id is not None:
                    return ready_id
        return None

    async def get_messages_to_proceed(self, chat_id: int) -> list[TGInbox]:
        """Выбрать сообщения готовые к обработке по chat_id."""
        stmt = (
            select(TGInbox)
            .where(
                TGInbox.processed_at.is_(None),
                TGInbox.attempts < self._max_attempts,
                TGInbox.chat_id == chat_id,
            )
            .order_by(TGInbox.message_id)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def mark_success(self, messages: list[TGInbox]) -> None:
        for m in messages:
            m.processed_at = func.now()

    async def mark_failure(self, messages: list[TGInbox], reason: str) -> None:
        for m in messages:
            m.reason = reason
            m.attempts += 1

    async def delete_by_retention(self, retention_period: timedelta) -> None:
        stmt = delete(TGInbox).where(
            TGInbox.processed_at < func.now() - retention_period
        )
        await self._session.execute(stmt)
