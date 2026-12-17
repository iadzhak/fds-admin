import asyncio

from dotenv import load_dotenv

load_dotenv()

from src.core import SessionLocal
from src.workers import InboxWorker


async def main():
    worker = InboxWorker(SessionLocal)
    await worker.run()


if __name__ == '__main__':
    asyncio.run(main())
