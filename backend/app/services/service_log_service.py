from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.repositories.service_log_repo import ServiceLogRepository
from app.models.service_detail import ServiceDetail
from app.models.service_log import ServiceLog
from app.schemas.service_log_schema import ServiceLogCreate


class ServiceLogService:
    def __init__(self, service_log_repo: ServiceLogRepository):
        self.service_log_repo = service_log_repo

    async def create_service_record(
        self,
        data: ServiceLogCreate,
        completed_by: UUID | None = None,
    ) -> ServiceLog:
        service_log = ServiceLog(
            id=uuid4(),
            appointment_id=data.appointment_id,
            total_amount=data.total_amount,
            completed_at=datetime.now(timezone.utc),
            completed_by=completed_by,
            diagnosis=data.diagnosis,
            work_performed=data.work_performed,
        )

        details = [
            ServiceDetail(
                id=uuid4(),
                service_log_id=service_log.id,
                part_id=item.part_id,
                quantity=item.quantity,
                price_applied=item.price_applied,
            )
            for item in data.details
        ]

        return await self.service_log_repo.create_log_with_details(service_log, details)

    async def get_log_by_id(self, service_log_id: UUID) -> ServiceLog | None:
        return await self.service_log_repo.get_log_by_id(service_log_id)

    async def get_logs_by_appointment(self, appointment_id: UUID) -> ServiceLog | None:
        return await self.service_log_repo.get_by_appointment(appointment_id)

    async def get_all_logs(self):
        return await self.service_log_repo.get_all_logs()

    async def get_logs_by_store(self, store_id: UUID):
        return await self.service_log_repo.get_logs_by_store(store_id)

    async def get_logs_by_user(self, user_id: UUID):
        return await self.service_log_repo.get_logs_by_user(user_id)

    async def get_logs_by_vehicle(self, vehicle_id: UUID):
        return await self.service_log_repo.get_logs_by_vehicle(vehicle_id)

    async def update_service_record(self, service_log: ServiceLog, details):
        return await self.service_log_repo.update_log_with_details(service_log, details)

    async def delete_service_record(self, service_log_id: UUID) -> None:
        await self.service_log_repo.delete_log(service_log_id)