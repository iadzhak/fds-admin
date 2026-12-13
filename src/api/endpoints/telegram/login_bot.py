from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from telethon.errors import AccessTokenExpiredError, AccessTokenInvalidError

from src.deps import TelegramDep

from .common import login_step

router = APIRouter()


class BotLoginIn(BaseModel):
    bot_token: str


@router.post('/login/bot')
async def login_bot(tg: TelegramDep, data: BotLoginIn):
    token = data.bot_token.strip()
    if not token:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, 'Введите токен бота.')

    async with login_step(tg):
        try:
            await tg.sign_in(bot_token=token)
        except (AccessTokenInvalidError, AccessTokenExpiredError) as exc:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, 'Токен бота недействителен или истёк.'
            ) from exc
    return {'status': 'ok'}
