from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime

from aiogoogle import Aiogoogle
from aiogoogle.auth.creds import ClientCreds, UserCreds
from fastapi import status

from src.clients.google_calendar.errors import translate_errors
from src.core.exc import GoogleError

GOOGLE_CALENDAR_SCOPES = ['https://www.googleapis.com/auth/calendar']
MAX_RESULTS = 250  # максимум, который отдаёт Google за один запрос

CredsRefreshedCallback = Callable[[dict], Awaitable[None]]


def _parse_dt(data: dict[str, str]) -> datetime:
    return datetime.fromisoformat(data.get('dateTime') or data.get('date'))


@dataclass(frozen=True, slots=True)
class GoogleEvent:
    colorId: int | None
    start: datetime
    end: datetime
    summary: str | None
    description: str | None

    @classmethod
    def from_response(cls, data: dict) -> 'GoogleEvent':
        color_id: str | None = data.get('colorId')
        return cls(
            colorId=int(color_id) if color_id else None,
            start=_parse_dt(data['start']),
            end=_parse_dt(data['end']),
            summary=data.get('summary'),
            description=data.get('description'),
        )


class GoogleCalendar:
    def __init__(
        self,
        calendar_id: str,
        user_creds: dict | None,
        client_creds: dict,
        on_creds_refreshed: CredsRefreshedCallback | None = None,
    ) -> None:
        self._calendar_id = calendar_id
        self._user_creds = UserCreds(**(user_creds or {}))
        self._client_creds = ClientCreds(**client_creds, scopes=GOOGLE_CALENDAR_SCOPES)
        self._on_creds_refreshed = on_creds_refreshed

    def _check_creds(self):
        if not self._user_creds.get('access_token') and not self._user_creds.get(
            'refresh_token'
        ):
            raise GoogleError(
                'Google-креды не найдены. Пройдите авторизацию.',
                status_code=status.HTTP_403_FORBIDDEN,
            )

    def get_authorize_uri(self, redirect_uri: str) -> str:
        """Получить ссылку для авторизации."""
        self._client_creds.redirect_uri = redirect_uri
        return Aiogoogle().oauth2.authorization_url(
            client_creds=self._client_creds,
            access_type='offline',  # иначе Google не выдаёт refresh_token
            prompt='consent',
        )

    async def build_user_creds(self, code: str) -> None:
        """Получение user creds по callback code."""
        with translate_errors():
            user_creds = await Aiogoogle().oauth2.build_user_creds(
                grant=code, client_creds=self._client_creds
            )
        if self._on_creds_refreshed is None:
            raise RuntimeError('Не задан callback для обновления user creds.')
        self._user_creds = UserCreds(**user_creds)
        await self._on_creds_refreshed(dict(self._user_creds))

    async def _refresh_creds(self, aiogoogle: Aiogoogle) -> None:
        """Обновляет access_token, если он истёк, и сохраняет новые креды через колбэк."""
        if not self._user_creds.get('refresh_token'):
            return
        with translate_errors():
            refreshed, creds = await aiogoogle.oauth2.refresh(
                self._user_creds, self._client_creds
            )
        if not refreshed:
            return
        self._user_creds = UserCreds(**creds)
        if self._on_creds_refreshed is not None:
            await self._on_creds_refreshed(dict(self._user_creds))

    async def _get_events_iter(
        self, time_min: datetime, time_max: datetime
    ) -> AsyncIterator[GoogleEvent]:
        self._check_creds()
        async with Aiogoogle(
            user_creds=self._user_creds, client_creds=self._client_creds
        ) as aiogoogle:
            await self._refresh_creds(aiogoogle)
            with translate_errors():
                calendar = await aiogoogle.discover('calendar')
            page_token = None
            while True:
                with translate_errors():
                    response = await aiogoogle.as_user(
                        calendar.events.list(
                            calendarId=self._calendar_id,
                            maxResults=MAX_RESULTS,
                            orderBy='startTime',
                            singleEvents=True,
                            timeMin=time_min.isoformat(),
                            timeMax=time_max.isoformat(),
                            pageToken=page_token,
                        ),
                        user_creds=self._user_creds,
                    )
                for item in response.get('items', []):
                    yield GoogleEvent.from_response(item)
                page_token = response.get('nextPageToken')
                if not page_token:
                    break

    async def get_events(self, start: datetime, end: datetime) -> list[GoogleEvent]:
        return [event async for event in self._get_events_iter(start, end)]

    async def create_event(
        self,
        start: datetime,
        end: datetime,
        summary: str,
        description: str | None = None,
        color_id: str | None = None,
    ):
        self._check_creds()
        async with Aiogoogle(
            user_creds=self._user_creds, client_creds=self._client_creds
        ) as aiogoogle:
            await self._refresh_creds(aiogoogle)
            with translate_errors():
                calendar = await aiogoogle.discover('calendar')
                response = await aiogoogle.as_user(
                    calendar.events.insert(
                        calendarId=self._calendar_id,
                        json={
                            'start': {'dateTime': start.isoformat()},
                            'end': {'dateTime': end.isoformat()},
                            'colorId': color_id,
                            'summary': summary,
                            'description': description,
                        },
                    ),
                    user_creds=self._user_creds,
                )
                return response
