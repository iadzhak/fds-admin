import sentry_sdk
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.admin import AuthSessionMiddleware, admin
from src.api import router
from src.core import exceptions, settings
from src.lifespan import lifespan

if settings.sentry_dsn:
    sentry_sdk.init(dsn=settings.sentry_dsn)

app = FastAPI(lifespan=lifespan, middleware=[AuthSessionMiddleware])
app.include_router(router)
admin.mount_to(app)


@app.exception_handler(exceptions.BaseError)
async def exception_handler(request: Request, exc: exceptions.BaseError):
    return JSONResponse(
        content=exc.content,
        status_code=exc.status_code,
    )
