from datetime import timedelta

from sqlalchemy import delete, func, select, tuple_

from src.core import const
from src.models import Dialog
from src.repos.base import BaseRepo


class DialogRepo(BaseRepo):
    async def get(self, chat_id: int) -> Dialog | None:
        stmt = select(Dialog).where(
            Dialog.chat_id == chat_id, Dialog.finished_at.is_(None)
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, chat_id: int, topic: str) -> Dialog:
        dialog = Dialog(chat_id=chat_id, topic=topic[: const.DIALOG_TOPIC_MAX_LENGTH])
        self._session.add(dialog)
        await self._session.flush()
        return dialog

    async def mark_finished(self, dialog: Dialog, reason: str | None = None) -> None:
        dialog.finished_at = func.now()
        dialog.reason = reason

    async def list_for_retention(
        self, retention_period: timedelta
    ) -> list[tuple[int, int]]:
        stmt = select(Dialog.chat_id, Dialog.dialog_id).where(
            Dialog.finished_at < func.now() - retention_period
        )
        result = await self._session.execute(stmt)
        return [(chat_id, dialog_id) for chat_id, dialog_id in result]

    async def delete_many(self, keys: list[tuple[int, int]]) -> None:
        # Two bind parameters per key; keep each statement below the driver limit.
        batch_size = 1000
        for start in range(0, len(keys), batch_size):
            batch = keys[start : start + batch_size]
            stmt = delete(Dialog).where(
                tuple_(Dialog.chat_id, Dialog.dialog_id).in_(batch)
            )
            await self._session.execute(stmt)

    async def delete(self, chat_id: int, dialog_id: int) -> None:
        stmt = delete(Dialog).where(
            Dialog.chat_id == chat_id, Dialog.dialog_id == dialog_id
        )
        await self._session.execute(stmt)
