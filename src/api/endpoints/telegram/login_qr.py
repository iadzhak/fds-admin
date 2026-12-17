import asyncio
import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from telethon import errors

from src.core import const, get_logger
from src.deps import TelegramDep

from .common import login_step

router = APIRouter()
logger = get_logger('telegram')


def qr_message(**fields):
    return json.dumps(fields, ensure_ascii=False) + '\n'


async def qr_events(qr):
    try:
        while True:
            # Telethon installs the update handler before the first await in wait().
            waiter = asyncio.Task(
                qr.wait(), loop=asyncio.get_running_loop(), eager_start=True
            )
            try:
                yield qr_message(
                    next_step='scan_qr',
                    qr_url=qr.url,
                    expires_at=qr.expires.isoformat(),
                )
                me = await waiter
            except TimeoutError:
                await qr.recreate()
                continue
            finally:
                if not waiter.done():
                    waiter.cancel()
                    await asyncio.gather(waiter, return_exceptions=True)
            logger.info('Telegram подключен. ID аккаунта: %s', me.id)
            yield qr_message(next_step=None)
            return
    except errors.SessionPasswordNeededError:
        yield qr_message(next_step=const.TG_LOGIN_ENTER_PASSWORD)
    except errors.FloodWaitError as exc:
        yield qr_message(error='Повторите попытку позже.', retry_after=exc.seconds)
    except Exception:
        logger.exception('Ошибка при ожидании входа в Telegram по QR.')
        yield qr_message(error='Не удалось завершить вход по QR.')


@router.post('/login/qr', response_class=StreamingResponse)
async def login_qr(tg: TelegramDep):
    async with login_step(tg):
        qr = await tg.qr_login()
    return StreamingResponse(
        qr_events(qr),
        media_type='application/x-ndjson',
        headers={'Cache-Control': 'no-store', 'X-Accel-Buffering': 'no'},
    )
