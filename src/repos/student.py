from sqlalchemy.dialects.postgresql import insert

from src.core import const
from src.models import Student
from src.repos.base import BaseRepo


class StudentRepo(BaseRepo):
    async def get_by_id(self, student_id: int) -> Student | None:
        return await self._session.get(Student, student_id)

    async def create(
        self, first_name: str | None, last_name: str | None, student_id: int
    ) -> Student:
        """Идемпотентное создание по Telegram ID."""
        stmt = insert(Student).values(
            first_name=first_name[: const.PERSON_NAME_MAX_LENGTH]
            if first_name
            else None,
            last_name=last_name[: const.PERSON_NAME_MAX_LENGTH] if last_name else None,
            id=student_id,
        )
        stmt = stmt.on_conflict_do_update(
            index_elements=['id'], set_={'id': stmt.excluded.id}
        ).returning(Student)
        result = await self._session.execute(stmt)
        return result.scalar_one()
