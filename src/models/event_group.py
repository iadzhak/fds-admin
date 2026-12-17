from sqlalchemy import SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core import BaseORM, const


class EventGroup(BaseORM):
    __tablename__ = 'event_groups'

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    name: Mapped[str] = mapped_column(
        String(const.EVENT_GROUP_NAME_MAX_LENGTH), nullable=False, unique=True
    )
    pattern: Mapped[str] = mapped_column(
        String(const.EVENT_GROUP_PATTERN_MAX_LENGTH), nullable=False, unique=True
    )
