import asyncio

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from telethon import TelegramClient, errors
from telethon.errors import FloodWaitError, UnauthorizedError

from src.core import SessionLocal, get_logger
from src.repos import TgOutboxRepo

logger = get_logger('outbox')


async def run_outbox_worker(app: FastAPI, interval: float = 2.0) -> None:
    while True:
        delay = interval
        try:
            await send_next(SessionLocal, app.state.telegram_client)
        except UnauthorizedError:
            delay = 60
            logger.warning('Telegram-клиент не авторизован. Повтор через %s с', delay)
        except FloodWaitError as exc:
            delay = max(interval, exc.seconds)
            logger.warning('Telegram запросил паузу в %s с', exc.seconds)
        except (
            ConnectionError,
            TimeoutError,
            errors.ServerError,
            errors.TimedOutError,
        ):
            delay = max(interval, 10)
            logger.exception('Сбой связи с Telegram. Повтор через %s с', delay)
        await asyncio.sleep(delay)


async def send_next(
    session_maker: async_sessionmaker[AsyncSession], client: TelegramClient
) -> None:
    async with session_maker() as session:
        outbox = TgOutboxRepo(session)
        message = await outbox.get_for_send()
        if not message:
            return
        try:
            await client.send_message(message.chat_id, message.text)
        except (
            errors.PeerIdInvalidError,
            errors.ChatWriteForbiddenError,
            errors.UserIsBlockedError,
            errors.InputUserDeactivatedError,
            errors.MessageEmptyError,
            errors.MessageTooLongError,
        ) as exc:
            logger.warning('Ошибка отправки в chat_id=%s: %s', message.chat_id, exc)
            await outbox.mark_failure(message, repr(exc))
        else:
            await outbox.mark_success(message)
        await session.commit()
