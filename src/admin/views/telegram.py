from starlette.requests import Request
from starlette.responses import Response
from starlette_admin import CustomView
from starlette_admin.routing import route


class TelegramView(CustomView):
    path = '/telegram'
    route_name = 'telegram'
    menu_label = 'Telegram'
    icon = 'fa-brands fa-telegram'

    @route('')
    async def index(self, request: Request) -> Response:
        return self._admin._template_response(
            request=request, name='telegram.html', context={'title': 'Telegram'}
        )


telegram_view = TelegramView()
