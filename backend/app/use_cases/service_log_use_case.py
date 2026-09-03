from app.domain.models.service_log import ServiceLog
from app.domain.models.service_detail import ServiceDetail
from app.domain.interfaces.i_service_log_repository import IServiceLogRepository
from app.presentation.schemas.service_log_schema import ServiceLogCreate
from uuid import uuid4
from datetime import datetime

class ServiceLogUseCase:
    def __init__(self, service_log_repo: IServiceLogRepository):
        self.service_log_repo = service_log_repo

    async def create_service_record(self, data: ServiceLogCreate) -> ServiceLog:
        service_log = ServiceLog(
            id=uuid4(),
            appointment_id=data.appointment_id,
            total_amount=data.total_amount,
            completed_at=datetime.utcnow()
        )
        
        details = [
            ServiceDetail(
                id=uuid4(),
                service_log_id=service_log.id,
                part_id=item.part_id,
                quantity=item.quantity,
                price_applied=item.price_applied
            ) for item in data.details
        ]
        
        return await self.service_log_repo.create_log_with_details(service_log, details)