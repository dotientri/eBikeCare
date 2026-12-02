from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.service_detail import ServiceDetail
from app.models.service_log import ServiceLog
from app.database.models.appointment_db import AppointmentModel
from app.database.models.service_detail_db import ServiceDetailModel
from app.database.models.service_log_db import ServiceLogModel


class ServiceLogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(item: ServiceLogModel) -> ServiceLog:
        return ServiceLog(**item.model_dump())

    async def get_by_appointment(self, appointment_id: UUID) -> Optional[ServiceLog]:
        result = await self.session.exec(select(ServiceLogModel).where(ServiceLogModel.appointment_id == appointment_id))
        item = result.first()
        return self._to_domain(item) if item else None

    async def create_log_with_details(self, service_log: ServiceLog, details: List[ServiceDetail]) -> ServiceLog:
        db_log = ServiceLogModel(**service_log.__dict__)
        self.session.add(db_log)
        await self.session.flush()

        for detail in details:
            db_detail = ServiceDetailModel(**detail.__dict__)
            self.session.add(db_detail)

        await self.session.commit()
        await self.session.refresh(db_log)
        return self._to_domain(db_log)

    async def update_log_with_details(self, service_log: ServiceLog, details: List[ServiceDetail]) -> ServiceLog:
        existing = await self.session.get(ServiceLogModel, service_log.id)
        if not existing:
            raise ValueError("service_log_not_found")
        existing.appointment_id = service_log.appointment_id
        existing.total_amount = service_log.total_amount
        existing.completed_at = service_log.completed_at
        existing.completed_by = service_log.completed_by
        existing.diagnosis = service_log.diagnosis
        existing.work_performed = service_log.work_performed

        for old_detail in await self.session.exec(select(ServiceDetailModel).where(ServiceDetailModel.service_log_id == service_log.id)):
            await self.session.delete(old_detail)

        for detail in details:
            self.session.add(ServiceDetailModel(**detail.__dict__))

        await self.session.commit()
        await self.session.refresh(existing)
        return self._to_domain(existing)

    async def delete_log(self, service_log_id: UUID) -> None:
        item = await self.session.get(ServiceLogModel, service_log_id)
        if item:
            await self.session.delete(item)
            await self.session.commit()

    async def get_all_logs(self) -> List[ServiceLog]:
        result = await self.session.exec(select(ServiceLogModel))
        return [self._to_domain(item) for item in result.all()]

    async def get_log_by_id(self, service_log_id: UUID) -> Optional[ServiceLog]:
        item = await self.session.get(ServiceLogModel, service_log_id)
        return self._to_domain(item) if item else None

    async def get_logs_by_store(self, store_id: UUID) -> List[ServiceLog]:
        result = await self.session.exec(select(ServiceLogModel))
        logs = []
        for item in result.all():
            appointment = await self.session.get(AppointmentModel, item.appointment_id)
            if appointment and appointment.store_id == store_id:
                logs.append(self._to_domain(item))
        return logs

    async def get_logs_by_user(self, user_id: UUID) -> List[ServiceLog]:
        result = await self.session.exec(select(ServiceLogModel))
        logs = []
        for item in result.all():
            appointment = await self.session.get(AppointmentModel, item.appointment_id)
            if appointment and appointment.customer_id == user_id:
                logs.append(self._to_domain(item))
        return logs

    async def get_logs_by_vehicle(self, vehicle_id: UUID) -> List[ServiceLog]:
        result = await self.session.exec(select(ServiceLogModel))
        logs = []
        for item in result.all():
            appointment = await self.session.get(AppointmentModel, item.appointment_id)
            if appointment and appointment.vehicle_id == vehicle_id:
                logs.append(self._to_domain(item))
        return logs