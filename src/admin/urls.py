from starlette.datastructures import URL, URLPath
from starlette.routing import Router
from starlette.types import ASGIApp, Receive, Scope, Send


class AdminURLPath(URLPath):
    def make_absolute_url(self, base_url: str | URL) -> URL:
        # Keep the deployment prefix while letting the browser supply the origin.
        return URL(super().make_absolute_url(base_url).path)


class AdminURLRouter:
    def __init__(self, router: Router):
        self.router = router

    def __getattr__(self, name: str):
        return getattr(self.router, name)

    def url_path_for(self, name: str, /, **path_params) -> URLPath:
        path = self.router.url_path_for(name, **path_params)
        if path.host or path.protocol == 'websocket':
            return path
        return AdminURLPath(path)


class AdminURLMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # Both Starlette Admin and our own views build links with Request.url_for.
        if scope['type'] == 'http':
            scope = {**scope, 'router': AdminURLRouter(scope['router'])}
        await self.app(scope, receive, send)
