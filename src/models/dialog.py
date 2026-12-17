from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core import BaseORM, const
from src.models.student import Student


class Dialog(BaseORM):
    __tablename__ = 'dialogs'

    __table_args__ = (
        Index(
            'uq_dialogs_open_chat_id',
            'chat_id',
            unique=True,
            postgresql_where=text('finished_at IS NULL'),
        ),
    )

    chat_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey('students.id', ondelete='CASCADE'), primary_key=True
    )
    dialog_id: Mapped[int] = mapped_column(
        BigInteger, autoincrement=True, primary_key=True
    )
    student: Mapped[Student] = relationship(viewonly=True)
    topic: Mapped[str] = mapped_column(
        String(const.DIALOG_TOPIC_MAX_LENGTH), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    reason: Mapped[str | None] = mapped_column(
        String(const.DIALOG_REASON_MAX_LENGTH), nullable=True
    )
