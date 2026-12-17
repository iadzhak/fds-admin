from collections.abc import AsyncIterator

from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from src.core.conf import settings

engine = create_async_engine(settings.db_uri)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session


class BaseORM(DeclarativeBase):
    """Base ORM model."""

    metadata = MetaData(
        naming_convention={
            'pk': '%(table_name)s_pkey',
            'uq': '%(table_name)s_%(column_0_N_name)s_key',
            'fk': '%(table_name)s_%(column_0_N_name)s_fkey',
            'ix': 'ix_%(table_name)s_%(column_0_N_name)s',
        }
    )
