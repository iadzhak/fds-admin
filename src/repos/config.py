from sqlalchemy import select, update

from src.models import Config
from src.repos.base import BaseRepo


class ConfigRepo(BaseRepo):
    _id = 1

    async def _create(self) -> Config:
        config = Config(id=self._id)
        self._session.add(config)
        await self._session.commit()
        return config

    async def get(self) -> Config:
        config = await self._session.get(Config, self._id)
        if not config:
            return await self._create()
        return config

    async def get_user_creds(self) -> dict | None:
        result = await self._session.execute(
            select(Config.user_creds).where(Config.id == self._id)
        )
        return result.scalar_one_or_none()

    async def refresh_user_creds(self, data: dict) -> None:
        await self._session.execute(
            update(Config).where(Config.id == self._id).values(user_creds=data)
        )
        await self._session.commit()
