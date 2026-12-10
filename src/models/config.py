from datetime import time

from sqlalchemy import CheckConstraint, SmallInteger, Time, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core import BaseORM


class Config(BaseORM):
    __tablename__ = "config"

    __table_args__ = (
        CheckConstraint("time_end > time_start", name="ck_time_start_end"),
        CheckConstraint(
            "lesson_duration > 0 AND lesson_duration <= 180", name="ck_lesson_duration"
        ),
    )

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)

    # Часы работы
    time_start: Mapped[time] = mapped_column(
        Time, nullable=False, server_default=text("'10:00:00'")
    )
    time_end: Mapped[time] = mapped_column(
        Time, nullable=False, server_default=text("'22:00:00'")
    )

    # Длительность урока (мин.)
    lesson_duration: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default=text("45")
    )

    # Google user creds
    user_creds: Mapped[dict] = mapped_column(JSONB, nullable=True)
