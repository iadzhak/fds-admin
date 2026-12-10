from typing import Any

from pydantic import ValidationError
from starlette.requests import Request
from starlette_admin import StringField
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.exceptions import FormValidationError
from starlette_admin.validators import length

from src.core import Phone
from src.models import Student


class StudentView(ModelView):
    icon = "fa-solid fa-people-group"

    menu_label = "Ученики"
    display_name = "Ученик"

    fields = [
        "id",
        StringField(
            "first_name", label="Имя", required=True, validators=[length(1, 25)]
        ),
        StringField(
            "last_name", label="Фамилия", required=True, validators=[length(1, 25)]
        ),
        StringField("phone", label="Телефон"),
        "tg_id",
    ]

    async def validate(self, request: Request, data: dict[str, Any]) -> None:
        await super().validate(request, data)

        try:
            data["phone"] = Phone(data["phone"])
        except ValidationError:
            raise FormValidationError(
                {"phone": "Некорректный номер телефона."}
            ) from None


student_view = StudentView(Student)
