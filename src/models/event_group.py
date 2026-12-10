from sqlalchemy import SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core import BaseORM


class EventGroup(BaseORM):
    __tablename__ = "event_groups"

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(25), nullable=False, unique=True)
    pattern: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
