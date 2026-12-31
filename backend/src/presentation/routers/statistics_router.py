from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.infrastructure.repositories.pg_statistics_query import PgStatisticsQuery
from src.presentation.dependencies import get_statistics_query

router = APIRouter(prefix="/api/statistics", tags=["Statistics"])


@router.get("/specialties", status_code=status.HTTP_200_OK)
async def get_specialty_statistics(
    start_date: date = Query(..., description="Ngày bắt đầu (YYYY-MM-DD)"),
    end_date: date = Query(..., description="Ngày kết thúc (YYYY-MM-DD)"),
    query: PgStatisticsQuery = Depends(get_statistics_query),
) -> list[dict]:
    if start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_date phải nhỏ hơn hoặc bằng end_date.",
        )
    return await query.get_specialty_summary(start_date, end_date)


@router.get("/slot-fill-rate", status_code=status.HTTP_200_OK)
async def get_slot_fill_rate(
    target_date: date = Query(..., description="Ngày cần thống kê (YYYY-MM-DD)"),
    query: PgStatisticsQuery = Depends(get_statistics_query),
) -> dict:
    rate = await query.get_slot_fill_rate(target_date)
    return {"target_date": target_date.isoformat(), "fill_rate": rate}