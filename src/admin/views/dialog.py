from sqlalchemy.orm import joinedload
from starlette.requests import Request
from starlette_admin import IntegerField, StringField
from starlette_admin.contrib.sqla import ModelView

from src.models.dialog import Dialog


class DialogView(ModelView):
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
