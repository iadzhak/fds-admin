from fastapi import APIRouter, status

from src.core import get_logger
from src.deps import IsSuperUser, TelegramDep, TelegramSetDep

from . import login_bot, login_phone, login_qr

router = APIRouter(dependencies=[IsSuperUser])
logger = get_logger('telegram')


@router.get('/logout', name='telegram_logout', status_code=status.HTTP_204_NO_CONTENT)
async def logout(tg: TelegramDep, tg_setup: TelegramSetDep):
    if await tg.is_user_authorized():
        await tg.log_out()
        logger.info('Telegram отключен.')
        await tg_setup()


@router.get('/health', name='telegram_health')
async def health(tg: TelegramDep):
    if await tg.is_user_authorized():
        me = await tg.get_me()
        return {'status': 'ok', 'client': {'id': me.id, 'username': me.username}}
    return {'status': 'offline'}


router.include_router(login_bot.router)
router.include_router(login_phone.router)
router.include_router(login_qr.router)
