from starlette.middleware import Middleware
from starlette.middleware.sessions import SessionMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette_admin.auth import AdminUser, AuthProvider, LoginFailed

from src.core import settings


class AuthBackend(AuthProvider):
    async def login(
        self,
        username: str,
        password: str,
        remember_me: bool,
        request: Request,
    ) -> Response | None:
        if (
            username == settings.superuser_login
            and password == settings.superuser_password
        ):
            request.session["username"] = username
            return
        raise LoginFailed("Некорректные данные.")

    async def authenticate(self, request: Request) -> AdminUser | None:
        username = request.session.get("username")
        if username == settings.superuser_login:
            return AdminUser(settings.superuser_login)
        return None

    async def logout(self, request: Request) -> Response | None:
        request.session.clear()


AuthSessionMiddleware = Middleware(SessionMiddleware, secret_key=settings.secret_key)
