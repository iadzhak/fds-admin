from contextlib import asynccontextmanager

from fastapi import HTTPException
from telethon import errors


@asynccontextmanager
async def login_step(tg):
    if await tg.is_user_authorized():
        raise HTTPException(409, 'Уже авторизован.')
    try:
        yield
    except errors.FloodWaitError as exc:
        raise HTTPException(
            429,
            'Повторите попытку позже.',
            headers={'Retry-After': str(exc.seconds)},
        ) from exc
