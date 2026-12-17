from src.repos.config import ConfigRepo
from src.repos.dialog import DialogRepo
from src.repos.event_group import EventGroupRepo
from src.repos.student import StudentRepo
from src.repos.teacher import TeacherRepo
from src.repos.tg_inbox import TgInboxRepo
from src.repos.tg_outbox import TgOutboxRepo

__all__ = [
    'ConfigRepo',
    'EventGroupRepo',
    'StudentRepo',
    'TeacherRepo',
    'TgInboxRepo',
    'TgOutboxRepo',
    'DialogRepo',
]
