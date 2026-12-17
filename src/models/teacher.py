from sqlalchemy import SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core import BaseORM, const


class Teacher(BaseORM):
    __tablename__ = 'teachers'

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    first_name: Mapped[str] = mapped_column(
        String(const.PERSON_NAME_MAX_LENGTH), nullable=False
    )
    last_name: Mapped[str] = mapped_column(
        String(const.PERSON_NAME_MAX_LENGTH), nullable=False
    )

    @property
    def full_name(self) -> str:
        return f'{self.first_name} {self.last_name}'
