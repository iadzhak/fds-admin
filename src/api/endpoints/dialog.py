from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.ai.booking.agent import build_agent_postgres_checkpointer
from src.ai.booking.state import dialog_thread_id
from src.deps import IsSuperUser

router = APIRouter(dependencies=[IsSuperUser])


class DialogMessage(BaseModel):
    type: str
    content: str | list[str | dict]


class DialogHistory(BaseModel):
    chat_id: int
    dialog_id: int
    messages: list[DialogMessage]


@router.get('/')
async def get_dialog(chat_id: int, dialog_id: int) -> DialogHistory:
    config = {'configurable': {'thread_id': dialog_thread_id(chat_id, dialog_id)}}
    async with build_agent_postgres_checkpointer() as agent:
        state = await agent.aget_state(config)

    if state.created_at is None:
        raise HTTPException(status_code=404, detail='История диалога не найдена')

    return DialogHistory(
        chat_id=chat_id,
        dialog_id=dialog_id,
        messages=[
            DialogMessage(type=message.type, content=message.content)
            for message in state.values.get('messages', [])
        ],
    )
