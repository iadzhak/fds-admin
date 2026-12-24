from pathlib import Path

from markdown_it import MarkdownIt
from starlette.requests import Request
from starlette.responses import Response
from starlette_admin import CustomView
from starlette_admin.routing import route

INSTRUCTION_FILE = Path(__file__).resolve().parents[1] / 'instruction.md'


class InstructionView(CustomView):
    path = '/'
    route_name = 'index'
    menu_label = 'Инструкция'
    icon = 'fa-solid fa-book'

    @route('')
    async def index(self, request: Request) -> Response:
        markdown = INSTRUCTION_FILE.read_text(encoding='utf-8')
        return self._admin._template_response(
            request=request,
            name='instruction.html',
            context={
                'title': self.title(request),
                'instruction': MarkdownIt('commonmark', {'html': False}).render(
                    markdown
                ),
            },
        )
