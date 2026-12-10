from sqlalchemy import select

from src.models import Teacher
from src.repos.base import BaseRepo


class TeacherRepo(BaseRepo):
    async def all(self) -> list[Teacher]:
        result = await self._session.execute(select(Teacher))
        return list(result.scalars().all())

    async def exists(self, _id: int) -> bool:
        result = await self._session.get(Teacher, _id)
        return bool(result)
