import asyncio
from pprint import pprint

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

from src.core import SessionLocal, settings
from src.repos import TeacherRepo, ConfigRepo
from src.clients import GoogleCalendar
from src.services import SlotCalculator
from src.ai.booking.state import Context
from src.ai.booking.agent import build_agent


async def main():
    configs = ConfigRepo(SessionLocal)
    async with SessionLocal() as session:
        agent = build_agent(InMemorySaver())
        conf = {'configurable': {'thread_id': 'test'}}
        config = await configs.get()
        ctx = Context(
            student_name='Анжелика Фронская',
            teachers=TeacherRepo(session),
            config=ConfigRepo(SessionLocal),
            calendar=GoogleCalendar(
                calendar_id=settings.calendar_id,
                user_creds=await configs.get_user_creds(),
                client_creds=settings.client_creds,
                on_creds_refreshed=configs.refresh_user_creds
            ),
            calculator=SlotCalculator(
                work_start=config.time_start,
                work_end=config.time_end,
                lesson_duration_minutes=config.lesson_duration,
                slot_step_minutes=config.slot_step,
            )
        )

        while msg := input():
            response = await agent.ainvoke(
                {'messages': [HumanMessage(msg)]},
                conf,
                context=ctx,
                version='v2'
            )
            for interrupt in response.interrupts:
                print(interrupt)
            print(response['messages'][-1].text)

        print()
        pprint(response)


if __name__ == '__main__':
    asyncio.run(main())
