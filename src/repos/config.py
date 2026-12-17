from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.models import Config


class ConfigRepo:
    _id = 1

    def __init__(self, session_maker: async_sessionmaker[AsyncSession]) -> None:
        self._session_maker = session_maker

    async def _create(self) -> Config:
        async with self._session_maker() as session:
            stmt = insert(Config).values(id=self._id)
            stmt = stmt.on_conflict_do_update(
                index_elements=['id'], set_={'id': stmt.excluded.id}
            )
            stmt = stmt.returning(Config)
            result = await session.execute(stmt)
            await session.commit()
            return result.scalar_one()

    async def get(self) -> Config:
        async with self._session_maker() as session:
            config = await session.get(Config, self._id)
        if not config:
            return await self._create()
        return config

    async def get_user_creds(self) -> dict | None:
        async with self._session_maker() as session:
            result = await session.execute(
                select(Config.user_creds).where(Config.id == self._id)
            )
            return result.scalar_one_or_none()

    async def refresh_user_creds(self, data: dict) -> None:
        async with self._session_maker() as session:
            await session.execute(
                update(Config).where(Config.id == self._id).values(user_creds=data)
            )
            await session.commit()
