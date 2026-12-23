from sqlalchemy.orm import joinedload
from starlette.requests import Request
from starlette.responses import Response
from starlette_admin import CustomView, IntegerField, StringField
from starlette_admin.actions import link_row_action
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.routing import route
from starlette_admin.tools import iterdecode
from starlette_admin.types import RowActionsDisplayType

from src.models.dialog import Dialog


class DialogView(ModelView):
    row_actions_display_type = RowActionsDisplayType.ICON_LIST
    fields = [
        IntegerField('chat_id', label='chat_id'),
        Dialog.dialog_id,
        StringField(
            'client',
            label='Клиент',
            searchable=False,
            orderable=False,
            getter=lambda request, obj: obj.student.full_name,
        ),
        Dialog.topic,
        Dialog.created_at,
        Dialog.finished_at,
        Dialog.reason,
    ]

    @link_row_action(
        name='history',
        text='Прочитать диалог',
        icon_class='fa-solid fa-comments',
    )
    def read_dialog(self, request: Request, pk: str) -> str:
        chat_id, dialog_id = iterdecode(pk)
        return str(
            request.url_for(
                'admin:dialog_history', chat_id=chat_id, dialog_id=dialog_id
            )
        )

    def get_list_query(self, request: Request):
        return super().get_list_query(request).options(joinedload(Dialog.student))

    def get_detail_query(self, request: Request):
        return super().get_detail_query(request).options(joinedload(Dialog.student))

    def can_create(self, request: Request) -> bool:
        return False

    def can_edit(self, request: Request) -> bool:
        return False

    def can_delete(self, request: Request) -> bool:
        return False


dialog_view = DialogView(
    Dialog, icon='fa-solid fa-comments', menu_label='Диалоги', display_name='Диалог'
)


class DialogHistoryView(CustomView):
    path = '/dialogs/{chat_id}/{dialog_id:int}/history'
    route_name = 'dialog_history'
    add_to_menu = False

    @route('')
    async def index(self, request: Request) -> Response:
        chat_id = request.path_params['chat_id']
        dialog_id = request.path_params['dialog_id']
        return self._admin._template_response(
            request=request,
            name='dialog_history.html',
            context={
                'title': f'Диалог №{dialog_id}',
                'list_url': request.url_for('admin:list', key=dialog_view.key),
                'history_url': request.url_for('get_dialog').include_query_params(
                    chat_id=chat_id, dialog_id=dialog_id
                ),
            },
        )


dialog_history_view = DialogHistoryView()
