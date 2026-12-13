from src.api.endpoints.google import router as google_router
from src.api.endpoints.report import router as report_router
from src.api.endpoints.telegram import router as telegram_router

__all__ = ['google_router', 'report_router', 'telegram_router']
