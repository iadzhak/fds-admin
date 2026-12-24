from langchain.messages import ToolMessage
from langchain.tools import ToolRuntime, tool
from langgraph.types import Command

from src.ai.booking.state import Context


@tool(return_direct=True)
async def handoff(reason: str, runtime: ToolRuntime[Context]):
    """Передать запрос администратору.
    Args:
        reason: короткое описание запроса
    """
    return Command(
        update={
            'handoff': True,
            'result': reason,
            'messages': [
                ToolMessage(
                    content='Запрос передан администратору.',
                    tool_call_id=runtime.tool_call_id,
                )
            ],
        }
    )


@tool(return_direct=True)
async def finish(result: str, runtime: ToolRuntime[Context]):
    """Завершить диалог.
    Args:
        result: короткое описание результата диалога.
    """
    return Command(
        update={
            'finished': True,
            'result': result,
            'messages': [
                ToolMessage(content='Диалог закрыт.', tool_call_id=runtime.tool_call_id)
            ],
        }
    )
