from starlette.middleware import Middleware
from starlette_admin import I18nConfig
from starlette_admin.contrib.sqla import Admin

from src.admin.auth import AuthBackend
from src.admin.urls import AdminURLMiddleware
from src.admin.views import (
    config_view,
    dialog_history_view,
    dialog_view,
    event_group_view,
    google_view,
    report_view,
    student_view,
    teacher_view,
    telegram_view,
    tg_inbox_view,
    tg_outbox_view,
)
from src.admin.views.instruction import InstructionView
from src.core import SessionLocal, settings

i18n_config = I18nConfig(default_locale='ru')

admin = Admin(
    SessionLocal,
    index_view=InstructionView(),
    middlewares=[Middleware(AdminURLMiddleware)],
    i18n_config=i18n_config,
    title='Admin panel',
    auth_provider=AuthBackend(),
    secret_key=settings.secret_key,
    static_dir='src/admin/static',
    templates_dir='src/admin/templates',
)

admin.add_view(student_view)
admin.add_view(teacher_view)
admin.add_view(report_view)
admin.add_view(event_group_view)
admin.add_view(google_view)
admin.add_view(telegram_view)
admin.add_view(dialog_view)
admin.add_view(dialog_history_view)
admin.add_view(tg_inbox_view)
admin.add_view(tg_outbox_view)
admin.add_view(config_view)
