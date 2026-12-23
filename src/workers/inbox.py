import asyncio

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.ai import Context, build_agent_postgres_checkpointer, classify_message
from src.ai.booking.state import dialog_thread_id
from src.clients import GoogleCalendar
from src.core import clock, get_logger, settings
from src.models import Student
from src.repos import (
    ConfigRepo,
    DialogRepo,
    StudentRepo,
    TeacherRepo,
    TgInboxRepo,
    TgOutboxRepo,
)
from src.services import SlotCalculator

logger = get_logger('inbox')

checkpointer = InMemorySaver()


class InboxWorker:
    def __init__(self, session_maker: async_sessionmaker[AsyncSession]) -> None:
        self._session_maker = session_maker
        self._config_repo = ConfigRepo(session_maker)

    async def run(self) -> None:
        logger.info('Воркер запущен.')
        while True:
            try:
                async with self._session_maker() as session:
                    await self._run_once(session)
            except Exception as e:
                logger.exception(e)
                break
            await asyncio.sleep(1)
        logger.info('Воркер остановлен')

    async def _run_once(self, session: AsyncSession) -> None:
        inbox = TgInboxRepo(session)
        outbox = TgOutboxRepo(session)
        students = StudentRepo(session)
        dialogs = DialogRepo(session)
        conf = await self._config_repo.get()
        # получить доступный чат
        chat_id = await inbox.get_chat_id()
        if not chat_id:
            return
        # получить сообщения
        logger.info('[chat_id: %s] Начало обработка чата', chat_id)
        messages = await inbox.get_messages_to_proceed(chat_id)
        # если стоит handoff то завершить обработку
        student = await students.get_by_id(chat_id)
        if not student:
            logger.warning('[chat_id: %s] Ученик с таким тг не найден!', chat_id)
            await inbox.mark_failure(messages, 'Ученик не найден.')
            await session.commit()
            return
        if student.handoff_until and clock.is_handoff(student.handoff_until):
            await inbox.mark_success(messages)
            await session.commit()
            return
        # склеить сообщения в одно
        msg = '\n'.join(m.text for m in messages)
        # если есть активный диалог то направить в соответствующему агенту
        dialog = await dialogs.get(chat_id)
        if not dialog:
            # если нету активных диалогов произвести классификацию через ml
            logger.info('[chat_id: %s] Классифицирую тему обращения.', chat_id)
            try:
                topic, _ = classify_message(msg)
            except Exception as e:
                logger.exception(
                    '[chat_id: %s] Ошибка классификации сообщений чата.', chat_id
                )
                await inbox.mark_failure(
                    messages, f'Ошибка классификатора: {type(e).__name__}'
                )
                await session.commit()
                return

            logger.info('[chat_id: %s] Выбрана тема обращения: %s', chat_id, topic)
        else:
            topic = dialog.topic

        # направить агенту
        match topic:
            case 'booking':
                # создать диалог если его еще не было
                new_dialog = False
                if not dialog:
                    dialog = await dialogs.create(chat_id, topic)
                    new_dialog = True

                configurable = {
                    'configurable': {
                        'thread_id': dialog_thread_id(chat_id, dialog.dialog_id)
                    }
                }
                ctx = await self._build_context(student, session)
                try:
                    async with build_agent_postgres_checkpointer() as agent:
                        result = await agent.ainvoke(
                            {'messages': [HumanMessage(msg)]}, configurable, context=ctx
                        )
                except Exception as e:
                    logger.exception('[chat_id: %s] Ошибка генерации ответа.', chat_id)
                    await inbox.mark_failure(
                        messages, f'Ошибка ии агента: {type(e).__name__}'
                    )
                    if new_dialog:
                        await dialogs.delete(chat_id, dialog.dialog_id)
                    await session.commit()
                    return
                handoff = result.get('handoff')
                finished = result.get('finished')

                # если handoff то передать последнее сообщение и завершить диалог
                if handoff or finished:
                    if handoff:
                        student.handoff_until = clock.set_handoff(conf.handoff_delta)
                    await dialogs.mark_finished(dialog, result.get('result'))
                    if not new_dialog:
                        await outbox.create(
                            chat_id=chat_id, text=result['messages'][-1].text
                        )
                else:
                    if new_dialog:
                        # добавить к ответу агента инфо об общении с ии
                        await outbox.create(
                            chat_id,
                            'Привет! 👋\n'
                            'Я ии помощник 🤖, я могу вас записать на индивидуальный урок!\n',
                        )
                    # положить в outbox
                    await outbox.create(
                        chat_id=chat_id, text=result['messages'][-1].text
                    )

                await inbox.mark_success(messages)
            case _:
                await inbox.mark_success(messages)
                student.handoff_until = clock.set_handoff(conf.handoff_delta)
                logger.info('[chat_id: %s] Не обрабатываемая тема: %s.', chat_id, topic)

        await session.commit()
        logger.info('[chat_id: %s] Обработка завершена.', chat_id)

    async def _build_context(self, student: Student, session: AsyncSession) -> Context:
        configs = self._config_repo
        config = await configs.get()
        calendar = GoogleCalendar(
            calendar_id=settings.calendar_id,
            user_creds=await configs.get_user_creds(),
            client_creds=settings.client_creds,
            on_creds_refreshed=configs.refresh_user_creds,
        )
        calculator = SlotCalculator(
            work_start=config.time_start,
            work_end=config.time_end,
            lesson_duration_minutes=config.lesson_duration,
            slot_step_minutes=config.slot_step,
        )
        return Context(
            student_name=student.full_name,
            teachers=TeacherRepo(session),
            config=configs,
            calendar=calendar,
            calculator=calculator,
        )
