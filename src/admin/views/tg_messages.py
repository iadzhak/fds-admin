from sqlalchemy.orm import joinedload
from starlette.requests import Request
from starlette_admin import StringField
from starlette_admin.contrib.sqla import ModelView

from src.models import TGInbox, TGOutbox


class TelegramMessageView(ModelView):
    def __init__(self, model, **kwargs):
        self.fields = list(model.__table__.columns.keys())
        index = self.fields.index('chat_id') + 1
        self.fields.insert(
            index,
            StringField(
                'client',
                label='Клиент',
                searchable=False,
                orderable=False,
                getter=lambda request, obj: obj.student.full_name,
            ),
        )
        super().__init__(model, **kwargs)

    def get_list_query(self, request: Request):
        return super().get_list_query(request).options(joinedload(self.model.student))

    def get_detail_query(self, request: Request):
        return super().get_detail_query(request).options(joinedload(self.model.student))

    def can_create(self, request: Request) -> bool:
        return False

    def can_edit(self, request: Request) -> bool:
        return False

    def can_delete(self, request: Request) -> bool:
        return False


tg_inbox_view = TelegramMessageView(
    TGInbox,
    icon='fa-solid fa-inbox',
    menu_label='Входящие Telegram',
    display_name='Входящее сообщение',
)

tg_outbox_view = TelegramMessageView(
    TGOutbox,
    icon='fa-solid fa-paper-plane',
    menu_label='Исходящие Telegram',
    display_name='Исходящее сообщение',
)
