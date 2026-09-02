
from abc import ABC, abstractmethod
from typing import Optional, List
from uuid import UUID
from app.domain.models.service_log import ServiceLog
from app.domain.models.service_detail import ServiceDetail


class IServiceLogRepository(ABC):
    @abstractmethod
    async def get_by_appointment(self, appointment_id: UUID) -> Optional[ServiceLog]:
        pass

    @abstractmethod
    async def create_log_with_details(self, service_log: ServiceLog, details: List[ServiceDetail]) -> ServiceLog:
        pass
    
    @abstractmethod
    async def update_log_with_details(self, service_log: ServiceLog, details: List[ServiceDetail]) -> ServiceLog:
        pass
    
    @abstractmethod
    async def delete_log(self, service_log_id: UUID) -> None:
        pass
    
    @abstractmethod
    async def get_all_logs(self) -> List[ServiceLog]:
        pass
    
    @abstractmethod
    async def get_log_by_id(self, service_log_id: UUID) -> Optional[ServiceLog]:
        pass
    
    @abstractmethod
    async def get_logs_by_store(self, store_id: UUID) -> List[ServiceLog]:
        pass
    
    @abstractmethod
    async def get_logs_by_user(self, user_id: UUID) -> List[ServiceLog]:
        pass
    
    @abstractmethod
    async def get_logs_by_vehicle(self, vehicle_id: UUID) -> List[ServiceLog]:
        pass
    
    