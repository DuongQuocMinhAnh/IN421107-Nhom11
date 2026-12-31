from datetime import date

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces.statistics_query import IStatisticsQuery


class PgStatisticsQuery(IStatisticsQuery):
    """Read-only SQL query implementation for clinic appointment statistics."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_visit_count_by_specialty(
        self, start_date: date, end_date: date
    ) -> dict[str, int]:
        sql = text("""
            SELECT
                s.name AS specialty,
                COUNT(a.id) FILTER (WHERE a.status = 'COMPLETED') AS completed_count
            FROM specialties s
            LEFT JOIN doctors d ON d.specialty_id = s.id
            LEFT JOIN time_slots ts ON ts.doctor_id = d.id
            LEFT JOIN appointments a
                ON a.time_slot_id = ts.id
               AND a.appointment_date BETWEEN :start_date AND :end_date
            GROUP BY s.id, s.name
            ORDER BY completed_count DESC
        """)
        result = await self._session.execute(
            sql, {"start_date": start_date, "end_date": end_date}
        )
        return {row.specialty: int(row.completed_count) for row in result.all()}

    async def get_specialty_summary(
        self, start_date: date, end_date: date
    ) -> list[dict]:
        """Detailed specialty report: completed count, cancelled count, and cancel rate."""
        sql = text("""
            SELECT
                s.name AS specialty,
                COUNT(a.id) AS total_appointments,
                COUNT(a.id) FILTER (WHERE a.status = 'COMPLETED') AS completed_count,
                COUNT(a.id) FILTER (WHERE a.status = 'CANCELLED') AS cancelled_count,
                COALESCE(
                    ROUND(
                        COUNT(a.id) FILTER (WHERE a.status = 'CANCELLED')::numeric
                        / NULLIF(COUNT(a.id), 0) * 100,
                        2
                    ),
                    0
                ) AS cancel_rate_percent
            FROM specialties s
            LEFT JOIN doctors d ON d.specialty_id = s.id
            LEFT JOIN time_slots ts ON ts.doctor_id = d.id
            LEFT JOIN appointments a
                ON a.time_slot_id = ts.id
               AND a.appointment_date BETWEEN :start_date AND :end_date
            GROUP BY s.id, s.name
            ORDER BY completed_count DESC
        """)
        result = await self._session.execute(
            sql, {"start_date": start_date, "end_date": end_date}
        )
        return [
            {
                "specialty": row.specialty,
                "total_appointments": int(row.total_appointments),
                "completed_count": int(row.completed_count),
                "cancelled_count": int(row.cancelled_count),
                "cancel_rate_percent": float(row.cancel_rate_percent),
            }
            for row in result.all()
        ]

    async def get_slot_fill_rate(self, target_date: date) -> float:
        sql = text("""
            SELECT COALESCE(
                SUM(CASE WHEN is_booked THEN 1 ELSE 0 END)::float / NULLIF(COUNT(*), 0),
                0.0
            ) AS fill_rate
            FROM time_slots
            WHERE slot_date = :target_date
        """)
        result = await self._session.execute(sql, {"target_date": target_date})
        return float(result.scalar_one() or 0.0)