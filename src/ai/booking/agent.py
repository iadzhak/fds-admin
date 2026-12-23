from contextlib import asynccontextmanager

from langchain.agents import create_agent
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from src.ai.booking.model import yandex_model
from src.ai.booking.prompt import build_prompt
from src.ai.booking.state import Context, State, dialog_thread_id
from src.ai.booking.tools import create_booking, finish, get_available_slots, handoff
from src.core import settings


def build_agent(checkpointer: BaseCheckpointSaver | None = None):
    return create_agent(
        model=yandex_model,
        state_schema=State,
        context_schema=Context,
        middleware=[build_prompt],
        tools=[handoff, get_available_slots, create_booking, finish],
        checkpointer=checkpointer,
    )


@asynccontextmanager
async def build_agent_postgres_checkpointer():
    async with AsyncPostgresSaver.from_conn_string(
        settings.db_uri_checkpointer
    ) as checkpointer:
        yield build_agent(checkpointer)


async def create_agent_schema():
    async with AsyncPostgresSaver.from_conn_string(
        settings.db_uri_checkpointer
    ) as checkpointer:
        await checkpointer.setup()


async def delete_dialog_threads(keys: list[tuple[int, int]]) -> None:
    if not keys:
        return
    async with build_agent_postgres_checkpointer() as agent:
        for chat_id, dialog_id in keys:
            await agent.checkpointer.adelete_thread(
                dialog_thread_id(chat_id, dialog_id)
            )
