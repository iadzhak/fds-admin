from starlette.requests import Request
from starlette_admin import IntegerField, TimeField
from starlette_admin.contrib.sqla import ModelView
from starlette_admin.validators import number_range

from src.models import Config


def time_start_end_validator(request, field, value, form_values) -> None:
    start = form_values["time_start"]
    end = form_values["time_end"]
    if start > end:
        raise ValueError("Время начала должно быть раньше времени окончания.")


class ConfigView(ModelView):
    icon = "fa-solid fa-wrench"

    menu_label = "Настройки"
    display_name = "Настройка"

    fields = [
        TimeField(
            "time_start",
            label="Время открытия",
            required=True,
            validators=[time_start_end_validator],
        ),
        TimeField(
            "time_end",
            label="Время закрытия",
            required=True,
            validators=[time_start_end_validator],
        ),
        IntegerField(
            "lesson_duration",
            label="Длительность урока (мин.)",
            required=True,
            validators=[number_range(1, 180)],
        ),
    ]

    def can_create(self, request: Request) -> bool:
        return False

    def can_delete(self, request: Request) -> bool:
        return False

    def can_export(self, request: Request) -> bool:
        return False

    def can_import(self, request: Request) -> bool:
        return False


config_view = ConfigView(Config)
