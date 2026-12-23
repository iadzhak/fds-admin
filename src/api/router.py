from fastapi import APIRouter

from src.api.endpoints import (
    dialog_router,
    google_router,
    report_router,
    telegram_router,
)

router = APIRouter(prefix='/api')

router.include_router(
    dialog_router,
    prefix='/dialog',
    tags=['Dialog'],
)

router.include_router(
    report_router,
    prefix='/report',
    tags=['Report'],
)

router.include_router(
    google_router,
    prefix='/google',
    tags=['Google'],
)

router.include_router(
    telegram_router,
    prefix='/telegram',
    tags=['Telegram'],
)
