from starlette.requests import Request
from starlette.responses import Response
from starlette_admin import CustomView
from starlette_admin.routing import route

from src.core import clock


class ReportView(CustomView):
    path = "/report"
    route_name = "report"
    menu_label = "Отчёт"
    icon = "fa-solid fa-file-excel"

    @route("")
    async def index(self, request: Request) -> Response:
        return self._admin._template_response(
            request=request,
            name="report.html",
            context={
                "title": self.title(request),
                "report_url": str(request.url_for("report")),
                "google_page_url": str(request.url_for("admin:google")),
                "today": clock.now().date().isoformat(),
            },
        )


report_view = ReportView()
