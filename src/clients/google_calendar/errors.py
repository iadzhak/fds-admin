import asyncio
from collections.abc import Iterator
from contextlib import contextmanager

import aiohttp
from aiogoogle.excs import AiogoogleError, HTTPError
from fastapi import status

from src.core.exc import GoogleError

_RETRYABLE_STATUSES = {429, 500, 502, 503}
_RETRYABLE_403_REASONS = {"rateLimitExceeded", "userRateLimitExceeded", "quotaExceeded"}


def _json(exc: HTTPError) -> dict:
    data = getattr(exc.res, "json", None)
    return data if isinstance(data, dict) else {}


def _retry_after(exc: HTTPError) -> float | None:
    headers = getattr(exc.res, "headers", None) or {}
    value = headers.get("Retry-After") or headers.get("retry-after")
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _error_reason(exc: HTTPError) -> str | None:
    error = _json(exc).get("error")
    if isinstance(error, str):  # OAuth-эндпоинт: {"error": "invalid_grant"}
        return error
    if isinstance(error, dict):  # API: {"error": {"errors": [{"reason": ...}]}}
        errors = error.get("errors") or [{}]
        return errors[0].get("reason")
    return None


def translate(exc: Exception) -> Exception:
    """Переводит ошибки aiogoogle/сети в доменные; неизвестные возвращает как есть."""
    if isinstance(exc, HTTPError):
        upstream_status = exc.res.status_code if exc.res is not None else None
        reason = _error_reason(exc)
        if reason in {"invalid_client", "unauthorized_client"}:
            return GoogleError(
                f"Google отклонил OAuth-клиент приложения: {reason}.",
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        if reason == "invalid_grant" or upstream_status == 401:
            return GoogleError(
                "Google отклонил авторизацию. Подключите аккаунт заново.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        if upstream_status == 504:
            return GoogleError(
                "Google не ответил вовремя.",
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            )
        if upstream_status in _RETRYABLE_STATUSES or (
            upstream_status == 403 and reason in _RETRYABLE_403_REASONS
        ):
            message = f"Google Calendar временно недоступен (HTTP {upstream_status})."
            retry_after = _retry_after(exc)
            if retry_after is not None:
                message += f" Повторите запрос через {retry_after:g} с."
            return GoogleError(message)
        if upstream_status == 403:
            return GoogleError(
                "Google отказал в доступе. Проверьте права на календарь.",
                status_code=status.HTTP_403_FORBIDDEN,
            )
        if upstream_status == 404:
            return GoogleError(
                "Google не нашёл календарь. Проверьте ID календаря и права доступа.",
                status_code=status.HTTP_502_BAD_GATEWAY,
            )
        message = "Ошибка Google API."
        if upstream_status is not None:
            message = f"Ошибка Google API (HTTP {upstream_status})."
        return GoogleError(message, status_code=status.HTTP_502_BAD_GATEWAY)
    if isinstance(exc, asyncio.TimeoutError):
        return GoogleError(
            "Google не ответил вовремя.", status_code=status.HTTP_504_GATEWAY_TIMEOUT
        )
    if isinstance(exc, aiohttp.ClientError):
        return GoogleError("Не удалось связаться с Google.")
    if isinstance(exc, AiogoogleError):
        return GoogleError(
            f"Ошибка aiogoogle: {exc}", status_code=status.HTTP_502_BAD_GATEWAY
        )
    return exc


@contextmanager
def translate_errors() -> Iterator[None]:
    try:
        yield
    except Exception as e:
        translated = translate(e)
        if translated is e:
            raise
        raise translated from e
