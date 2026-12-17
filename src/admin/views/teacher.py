from starlette_admin import IntegerField, StringField
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.validators import length, number_range

from src.core import const
from src.models import Teacher
from src.repos import TeacherRepo


async def validate_unique_id(request, field, value, form_values) -> None:
    teachers = TeacherRepo(request.state.session)
    if await teachers.exists(value):
        raise ValueError('Этот id уже занят.')


class TeacherView(ModelView):
    icon = 'fa-solid fa-user-tie'

    menu_label = 'Преподаватели'
    display_name = 'Преподаватель'

    fields = [
        IntegerField(
            'id',
            required=True,
            validators=[number_range(1, 32_767), validate_unique_id],
        ),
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
    ]

    show_pk_in_forms = True


teacher_view = TeacherView(Teacher)
