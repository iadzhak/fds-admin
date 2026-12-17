from collections.abc import Callable, Coroutine
from typing import Annotated, Any

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from telethon import TelegramClient

from src.clients import GoogleCalendar
from src.core import SessionLocal, get_session, settings
from src.lifespan import setup_telegram_client
from src.repos import ConfigRepo, EventGroupRepo, TeacherRepo
from src.services import ReportService


# Authentication
async def is_superuser(request: Request):
    if request.session.get('username') != settings.superuser_login:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Только для авторизованных пользователей.',
        )


IsSuperUser = Depends(is_superuser)

# DB Session & Repos
SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_config_repo() -> ConfigRepo:
    return ConfigRepo(SessionLocal)


async def get_teacher_repo(s: SessionDep) -> TeacherRepo:
    return TeacherRepo(s)


async def get_event_group_repo(s: SessionDep) -> EventGroupRepo:
    return EventGroupRepo(s)


ConfigDep = Annotated[ConfigRepo, Depends(get_config_repo)]
TeachersDep = Annotated[TeacherRepo, Depends(get_teacher_repo)]
EventGroupsDep = Annotated[EventGroupRepo, Depends(get_event_group_repo)]


# Calendar
async def get_calendar(config: ConfigDep) -> GoogleCalendar:
    return GoogleCalendar(
        calendar_id=settings.calendar_id,
        user_creds=await config.get_user_creds(),
        client_creds=settings.client_creds,
        on_creds_refreshed=config.refresh_user_creds,
    )


CalendarDep = Annotated[GoogleCalendar, Depends(get_calendar)]


# Report Service
async def get_report_service(
    calendar: CalendarDep, teachers: TeachersDep, event_groups: EventGroupsDep
) -> ReportService:
    return ReportService(
        calendar=calendar, teachers=teachers, event_groups=event_groups
    )


ReportServiceDep = Annotated[ReportService, Depends(get_report_service)]


# Telegram
async def get_telegram_client(request: Request) -> TelegramClient:
    return request.app.state.telegram_client


CoroutineCallback = Callable[[], Coroutine[Any, Any, None]]


async def set_telegram_client(request: Request) -> CoroutineCallback:
    async def helper():
        await setup_telegram_client(request.app)

    return helper


TelegramDep = Annotated[TelegramClient, Depends(get_telegram_client)]
TelegramSetDep = Annotated[CoroutineCallback, Depends(set_telegram_client)]
