from fastapi import status


class BaseError(Exception):
    """Базовый класс исключений."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR

    def __init__(self, msg: str | None = None, status_code: int | None = None):
        self.content = {"detail": msg or "Ошибка приложения."}
        self.status_code = status_code or self.status_code


class GoogleError(BaseError):
    """Google ошибки."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
