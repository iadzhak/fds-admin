from starlette_admin import StringField
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.validators import length

from src.core import const
from src.models import EventGroup


class EventGroupView(ModelView):
    icon = 'fa-solid fa-table-list'

    menu_label = 'Категории в отчете'
    display_name = 'Категория'

    fields = [
        StringField(
            'name',
            label='Название',
            required=True,
            validators=[length(1, const.EVENT_GROUP_NAME_MAX_LENGTH)],
        ),
        StringField(
            'pattern',
            label='Шаблон',
            required=True,
            validators=[length(1, const.EVENT_GROUP_PATTERN_MAX_LENGTH)],
        ),
    ]


event_group_view = EventGroupView(EventGroup)
