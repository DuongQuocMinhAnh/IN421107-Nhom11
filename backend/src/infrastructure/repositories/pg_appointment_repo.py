"""PostgreSQL (SQLAlchemy 2.0 Async) implementation of IAppointmentRepository."""

from datetime import date, datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces.repositories import IAppointmentRepository
from src.domain.entities.appointment import Appointment
from src.domain.enums.appointment_status import AppointmentStatus
from src.domain.exceptions.domain_error import SlotAlreadyBookedError


class AppointmentMapper:
    """Maps between pure Domain Appointment entities and SQLAlchemy AppointmentORM."""

    @staticmethod
    def to_entity(orm: Any) -> Appointment:
        """Convert an AppointmentORM row into a Domain Appointment entity."""
        created_at = orm.created_at
        if isinstance(created_at, datetime) and created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)

        return Appointment(
            id=orm.id,
            patient_id=orm.patient_id,
            time_slot_id=orm.time_slot_id,
            appointment_date=orm.appointment_date,
            qr_token=orm.qr_token,
            status=AppointmentStatus(orm.status),
            created_at=created_at,
        )

    @staticmethod
    def apply_to_orm(entity: Appointment, orm: Any) -> Any:
        """Copy fields from a Domain Appointment entity onto an ORM instance."""
        orm.id = entity.id
        orm.patient_id = entity.patient_id
        orm.time_slot_id = entity.time_slot_id
        orm.appointment_date = entity.appointment_date
        orm.qr_token = entity.qr_token
        orm.status = entity.status.value
        orm.created_at = entity.created_at
        return orm


class PgAppointmentRepository(IAppointmentRepository):
    """Async PostgreSQL repository for Appointment persistence and pagination."""

    def __init__(self, session: AsyncSession, orm_model: type[Any]) -> None:
        self._session = session
        self._orm_model = orm_model

    async def get_by_id(self, appointment_id: UUID) -> Appointment | None:
        stmt = select(self._orm_model).where(self._orm_model.id == appointment_id)
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return AppointmentMapper.to_entity(orm) if orm is not None else None

    async def get_by_qr_token(self, qr_token: str) -> Appointment | None:
        stmt = select(self._orm_model).where(self._orm_model.qr_token == qr_token)
        result = await self._session.execute(stmt)
        orm = result.scalar_one_or_none()
        return AppointmentMapper.to_entity(orm) if orm is not None else None

    async def list_by_patient(self, patient_id: UUID) -> list[Appointment]:
        stmt = (
            select(self._orm_model)
            .where(self._orm_model.patient_id == patient_id)
            .order_by(self._orm_model.created_at.desc())
        )
        result = await self._session.execute(stmt)
        return [AppointmentMapper.to_entity(row) for row in result.scalars().all()]

    async def list_paginated(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        patient_id: UUID | None = None,
        status: AppointmentStatus | None = None,
        appointment_date: date | None = None,
    ) -> tuple[list[Appointment], int]:
        filters = []
        if patient_id is not None:
            filters.append(self._orm_model.patient_id == patient_id)
        if status is not None:
            filters.append(self._orm_model.status == status.value)
        if appointment_date is not None:
            filters.append(self._orm_model.appointment_date == appointment_date)

        count_stmt = select(func.count()).select_from(self._orm_model)
        data_stmt = (
            select(self._orm_model)
            .order_by(self._orm_model.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        if filters:
            count_stmt = count_stmt.where(*filters)
            data_stmt = data_stmt.where(*filters)

        total = int((await self._session.execute(count_stmt)).scalar_one())
        rows = (await self._session.execute(data_stmt)).scalars().all()
        return [AppointmentMapper.to_entity(row) for row in rows], total

    async def save(self, appointment: Appointment) -> Appointment:
        stmt = select(self._orm_model).where(self._orm_model.id == appointment.id)
        existing = (await self._session.execute(stmt)).scalar_one_or_none()

        if existing is None:
            orm = AppointmentMapper.apply_to_orm(appointment, self._orm_model())
            self._session.add(orm)
        else:
            orm = AppointmentMapper.apply_to_orm(appointment, existing)

        try:
            await self._session.commit()
            await self._session.refresh(orm)
        except IntegrityError as exc:
            await self._session.rollback()
            raise SlotAlreadyBookedError(
                "Khung giờ này đã được đặt bởi lịch hẹn khác."
            ) from exc

        return AppointmentMapper.to_entity(orm)
