from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy import text as sql_text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core import BaseORM, const
from src.models.student import Student


class TGInbox(BaseORM):
    __tablename__ = 'tg_inbox'

    __table_args__ = (
        UniqueConstraint('chat_id', 'message_id', name='uq_chat_message'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    chat_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey('students.id', name='fk_tg_inbox_student', ondelete='CASCADE'),
        nullable=False,
    )
    message_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    text: Mapped[str] = mapped_column(
        String(const.TG_MESSAGE_TEXT_MAX_LENGTH), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    attempts: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default=sql_text('0')
    )
    reason: Mapped[str | None] = mapped_column(String(256), nullable=True)
    student: Mapped[Student] = relationship(viewonly=True)
