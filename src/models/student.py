from datetime import datetime

from sqlalchemy import BigInteger, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core import BaseORM, const


class Student(BaseORM):
    __tablename__ = 'students'

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    first_name: Mapped[str | None] = mapped_column(
        String(const.PERSON_NAME_MAX_LENGTH), nullable=True
    )
    last_name: Mapped[str | None] = mapped_column(
        String(const.PERSON_NAME_MAX_LENGTH), nullable=True
    )
    handoff_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    @property
    def full_name(self) -> str:
        return ' '.join(part for part in (self.first_name, self.last_name) if part)
