from datetime import date
from typing import Annotated, Self

from fastapi import APIRouter, Query, Response
from pydantic import BaseModel, model_validator

from src.deps import IsSuperUser, ReportServiceDep

router = APIRouter(dependencies=[IsSuperUser])


class ReportIn(BaseModel):
    start: date
    end: date

    @model_validator(mode="after")
    def validate_start_end(self) -> Self:
        if self.end < self.start:
            raise ValueError("Дата окончания должна быть не раньше даты начала.")
        return self

    @property
    def name(self) -> str:
        return f"{self.start.isoformat()}_{self.end.isoformat()}_"


@router.get("/")
async def report(
    period: Annotated[ReportIn, Query()], report_service: ReportServiceDep
):
    """Создает excel отчет."""
    data = await report_service.make_report(period.start, period.end)
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",  # .xlsx
        headers={
            "Content-Disposition": f'attachment; filename="{period.name}report.xlsx"'
        },
    )
