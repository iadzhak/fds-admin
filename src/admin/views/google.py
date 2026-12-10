from starlette.requests import Request
from starlette.responses import Response
from starlette_admin import CustomView
from starlette_admin.routing import route


class GoogleView(CustomView):
    path = "/google"
    route_name = "google"
    menu_label = "Google"
    icon = "fa-brands fa-google"

    @route("")
    async def index(self, request: Request) -> Response:
        return self._admin._template_response(
            request=request,
            name="google.html",
            context={
                "title": self.title(request),
                "health_url": str(request.url_for("health")),
                "logout_url": str(request.url_for("logout")),
                "auth_url": request.url_for("authorize"),
            },
        )


google_view = GoogleView()
