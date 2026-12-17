from starlette.requests import Request
from starlette_admin import DateTimeField, IntegerField, StringField
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.validators import length

from src.core import clock, const, settings
from src.models import Student


class HandoffField(DateTimeField):
    async def parse_form_data(self, request, form_data):
        value = await super().parse_form_data(request, form_data)
        if value is not None and value.tzinfo is None:
            return clock.to_local(value)
        return value

    async def serialize_value(self, request, value):
        return await super().serialize_value(
            request, value.astimezone(clock.now().tzinfo)
        )


class StudentView(ModelView):
    icon = 'fa-solid fa-people-group'

    menu_label = 'Ученики'
    display_name = 'Ученик'

    fields = [
        IntegerField('id', label='Telegram ID'),
        StringField(
            'first_name',
            label='Имя',
            required=True,
            validators=[length(1, const.PERSON_NAME_MAX_LENGTH)],
        ),
        StringField(
            'last_name',
            label='Фамилия',
            required=True,
            validators=[length(1, const.PERSON_NAME_MAX_LENGTH)],
        ),
        HandoffField('handoff_until', label=f'Ручной режим до ({settings.tz_name})'),
    ]

    exclude_fields_from_edit = ['id']
    exclude_fields_from_create = ['id']

    def can_create(self, request: Request) -> bool:
        return False


student_view = StudentView(Student)
