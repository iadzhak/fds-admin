from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from telethon.errors import AccessTokenExpiredError, AccessTokenInvalidError

from src.core import get_logger
from src.deps import TelegramDep

from .common import login_step

router = APIRouter()
logger = get_logger('telegram')


class BotLoginIn(BaseModel):
    bot_token: str


@router.post('/login/bot')
async def login_bot(tg: TelegramDep, data: BotLoginIn):
    token = data.bot_token.strip()
    if not token:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, 'Введите токен бота.')

    async with login_step(tg):
        try:
            me = await tg.sign_in(bot_token=token)
        except (AccessTokenInvalidError, AccessTokenExpiredError) as exc:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, 'Токен бота недействителен или истёк.'
            ) from exc
    logger.info('Telegram подключен. ID аккаунта: %s', me.id)
    return {'status': 'ok'}
