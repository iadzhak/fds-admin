from sqlalchemy import select

from src.models import EventGroup
from src.repos.base import BaseRepo


class EventGroupRepo(BaseRepo):
    async def all(self) -> list[EventGroup]:
        result = await self._session.execute(select(EventGroup))
        return list(result.scalars().all())
