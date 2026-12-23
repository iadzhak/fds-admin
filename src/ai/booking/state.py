from dataclasses import dataclass
from typing import NotRequired

from langchain.agents import AgentState

from src.clients import GoogleCalendar
from src.repos import ConfigRepo, TeacherRepo
from src.services import SlotCalculator


def dialog_thread_id(chat_id: int, dialog_id: int) -> str:
    return f'tg:{chat_id}:{dialog_id}'


class State(AgentState):
    handoff: NotRequired[bool]
    finished: NotRequired[bool]
    result: NotRequired[str]


@dataclass
class Context:
    student_name: str
    teachers: TeacherRepo
    config: ConfigRepo
    calendar: GoogleCalendar
    calculator: SlotCalculator
