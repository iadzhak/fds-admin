from src.admin.views.config import config_view
from src.admin.views.dialog import dialog_history_view, dialog_view
from src.admin.views.event_group import event_group_view
from src.admin.views.google import google_view
from src.admin.views.report import report_view
from src.admin.views.student import student_view
from src.admin.views.teacher import teacher_view
from src.admin.views.telegram import telegram_view
from src.admin.views.tg_messages import tg_inbox_view, tg_outbox_view

__all__ = [
    'dialog_history_view',
    'dialog_view',
    'config_view',
    'event_group_view',
    'google_view',
    'report_view',
    'student_view',
    'teacher_view',
    'telegram_view',
    'tg_inbox_view',
    'tg_outbox_view',
]
