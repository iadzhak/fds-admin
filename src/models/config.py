from datetime import time

from sqlalchemy import CheckConstraint, SmallInteger, Time, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core import BaseORM, const


class Config(BaseORM):
    __tablename__ = 'config'

    __table_args__ = (
        CheckConstraint('time_end > time_start', name='ck_time_start_end'),
        CheckConstraint(
            f'lesson_duration > 0 AND lesson_duration <= {const.MAX_LESSON_DURATION_MINUTES}',
            name='ck_lesson_duration',
        ),
        CheckConstraint(
            'handoff_delta >= 0 AND handoff_delta <= 5000', name='ck_handoff_delta'
        ),
        CheckConstraint('slot_step >= 0 AND slot_step <= 180', name='ck_slot_step'),
        CheckConstraint('retention_period_days > 0', name='ck_retention_period_days'),
    )

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)

    # Настройка времени
    time_start: Mapped[time] = mapped_column(
        Time, nullable=False, server_default=text("'10:00:00'")
    )
    time_end: Mapped[time] = mapped_column(
        Time, nullable=False, server_default=text("'22:00:00'")
    )

    lesson_duration: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default=text('45')
    )

    slot_step: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default=text('15')
    )

    # Google user creds
    user_creds: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Настройка ответа в чате
    handoff_delta: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default=text('15')
    )

    # Retention
    retention_period_days: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default=text('7')
    )
