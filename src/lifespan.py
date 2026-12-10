from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.core import SessionLocal
from src.deps import get_config_repo


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with SessionLocal() as s:
        config_repo = await get_config_repo(s)
        await config_repo.get()
    yield
