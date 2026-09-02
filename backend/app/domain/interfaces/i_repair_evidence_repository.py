
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID



from backend.app.domain.models.repair_evidence import RepairEvidence


class IRepairEvidenceRepository(ABC):
    @abstractmethod
    async def get_repair_evidence_by_appointment_id(self, appointment_id: UUID) -> Optional[RepairEvidence]:
        pass
    @abstractmethod
    async def get_repair_evidence_by_id(self, repair_evidence_id: UUID) -> Optional[RepairEvidence]:
        pass
    @abstractmethod
    async def get_repair_evidence_by_store_id(self, store_id: UUID) -> Optional[RepairEvidence]:
        pass
    @abstractmethod
    async def get_repair_evidence_by_user_id(self, user_id: UUID) -> Optional[RepairEvidence]:
        pass
    @abstractmethod
    async def get_all_repair_evidence(self) -> Optional[RepairEvidence]:
        pass
    @abstractmethod
    async def create_repair_evidence(self, repair_evidence: RepairEvidence) -> RepairEvidence:
        pass
    @abstractmethod
    async def update_repair_evidence(self, repair_evidence: RepairEvidence) -> RepairEvidence:
        pass
    @abstractmethod
    async def delete_repair_evidence(self, repair_evidence_id: UUID) -> None:
        pass