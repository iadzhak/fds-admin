from starlette_admin import StringField
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.validators import length

from src.models import EventGroup


class EventGroupView(ModelView):
    icon = "fa-solid fa-table-list"

    menu_label = "Категории в отчете"
    display_name = "Категория"

    fields = [
        StringField(
            "name", label="Название", required=True, validators=[length(1, 25)]
        ),
        StringField(
            "pattern", label="Шаблон", required=True, validators=[length(1, 50)]
        ),
    ]


event_group_view = EventGroupView(EventGroup)
