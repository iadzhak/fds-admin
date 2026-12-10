from datetime import timedelta

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import RedirectResponse

from src.core import clock
from src.deps import CalendarDep, ConfigDep, IsSuperUser

router = APIRouter()

GOOGLE_CALLBACK = "google_callback"
SUCCESS_REDIRECT = "admin:google"


@router.get("/auth", dependencies=[IsSuperUser])
async def authorize(calendar: CalendarDep, request: Request):
    redirect_uri = str(request.url_for(GOOGLE_CALLBACK))
    uri = calendar.get_authorize_uri(redirect_uri)
    return RedirectResponse(uri)


@router.get("/callback", name=GOOGLE_CALLBACK)
async def callback(
    calendar: CalendarDep,
    request: Request,
    code: str | None = None,
    error: str | None = None,
    error_description: str | None = None,
):
    redirect_uri = str(request.url_for(GOOGLE_CALLBACK))
    calendar.get_authorize_uri(redirect_uri)
    if error is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": error,
                "error_description": error_description,
            },
        )

    if code is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "code",
                "error_description": "Ошибка приложения. Не удалось пройти авторизацию в Google.",
            },
        )

    await calendar.build_user_creds(code)
    admin_url = request.url_for(SUCCESS_REDIRECT)
    return RedirectResponse(admin_url)


@router.get("/health")
async def health(calendar: CalendarDep):
    start = clock.now()
    end = start + timedelta(days=1)
    await calendar.get_events(start, end)
    return {"status": "ok"}


@router.get("/logout", dependencies=[IsSuperUser])
async def logout(config: ConfigDep):
    await config.refresh_user_creds({})
    return {"status": "ok"}
