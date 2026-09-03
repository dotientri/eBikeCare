from typing import Optional, List
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.domain.interfaces.i_service_log_repository import IServiceLogRepository
from app.domain.models.service_log import ServiceLog
from app.domain.models.service_detail import ServiceDetail
from app.infrastructure.db.models.service_log_db import ServiceLogModel
from app.infrastructure.db.models.service_detail_db import ServiceDetailModel

class ServiceLogRepository(IServiceLogRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_appointment(self, appointment_id: UUID) -> Optional[ServiceLog]:
        statement = select(ServiceLogModel).where(ServiceLogModel.appointment_id == appointment_id)
        result = await self.session.exec(statement)
        db_obj = result.first()
        if not db_obj:
            return None
        return ServiceLog(**db_obj.model_dump())

    async def create_log_with_details(self, service_log: ServiceLog, details: List[ServiceDetail]) -> ServiceLog:
        db_log = ServiceLogModel(**service_log.__dict__)
        self.session.add(db_log)
        
        for detail in details:
            db_detail = ServiceDetailModel(**detail.__dict__)
            self.session.add(db_detail)
            
        await self.session.commit()
        return service_log