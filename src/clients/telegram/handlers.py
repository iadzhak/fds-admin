from telethon import events

from src.core import SessionLocal, get_logger
from src.core.clock import is_handoff, set_handoff
from src.repos import ConfigRepo, StudentRepo, TgInboxRepo

logger = get_logger('telegram')


async def is_private_dialog(event: events.NewMessage.Event) -> bool:
    """Проверяет, что сообщение относится к личному чату с другим пользователем."""
    if not event.is_private:
        return False

    me = await event.client.get_me(input_peer=True)
    return me is not None and event.chat_id != me.user_id


async def on_incoming(event: events.NewMessage.Event):
    if not await is_private_dialog(event):
        return
    logger.info('Обработка входящего сообщения. Чат: %s', event.chat_id)
    async with SessionLocal() as session:
        student_repo = StudentRepo(session)
        tg_inbox_repo = TgInboxRepo(session)
        student = await student_repo.get_by_id(event.chat_id)
        if student is None:
            sender = await event.get_sender()
            if event.chat_id != sender.id:
                await session.rollback()
                raise RuntimeError(f'Ошибка. {event.chat_id} != {sender.id}.')
            student = await student_repo.create(
                first_name=sender.first_name,
                last_name=sender.last_name,
                student_id=sender.id,
            )
        if event.message.text and not is_handoff(student.handoff_until):
            await tg_inbox_repo.create(
                chat_id=event.chat_id,
                message_id=event.message.id,
                text=event.message.text,
            )
        await session.commit()


async def on_outgoing(event: events.NewMessage.Event):
    if not await is_private_dialog(event):
        return
    logger.info('Обработка исходящего сообщения. Чат: %s', event.chat_id)
    config_repo = ConfigRepo(SessionLocal)
    async with SessionLocal() as session:
        student_repo = StudentRepo(session)
        config = await config_repo.get()
        student = await student_repo.get_by_id(event.chat_id)
        if student is None:
            return
        student.handoff_until = set_handoff(config.handoff_delta)
        await session.commit()
