import asyncio

from alembic.config import Config
from dotenv import load_dotenv

from alembic import command


def main() -> None:
    load_dotenv()
    from src.ai.booking.agent import create_agent_schema

    command.upgrade(Config('alembic.ini'), 'head')
    asyncio.run(create_agent_schema())


if __name__ == '__main__':
    main()
