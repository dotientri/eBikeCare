from datetime import datetime
from typing import List
from uuid import UUID, uuid4

from app.domain.interfaces.i_repair_evidence_repository import IRepairEvidenceRepository
from app.domain.models.repair_evidence import RepairEvidence
from app.presentation.schemas.repair_evidence_schema import RepairEvidenceCreate


class RepairEvidenceUseCase:
    def __init__(self, evidence_repo: IRepairEvidenceRepository):
        self.evidence_repo = evidence_repo

    async def upload_evidence(self, data: RepairEvidenceCreate) -> RepairEvidence:
        evidence = RepairEvidence(
            id=uuid4(),
            appointment_id=data.appointment_id,
            part_name=data.part_name,
            photo_url=data.photo_url,
            uploaded_by=data.uploaded_by,
            uploaded_at=datetime.utcnow(),
        )
        return await self.evidence_repo.create_repair_evidence(evidence)

    async def get_evidence_for_appointment(self, appointment_id: UUID) -> List[RepairEvidence]:
        return await self.evidence_repo.get_repair_evidence_by_appointment_id(appointment_id)

    async def get_evidence_by_id(self, repair_evidence_id: UUID) -> RepairEvidence | None:
        return await self.evidence_repo.get_repair_evidence_by_id(repair_evidence_id)

    async def get_evidence_by_store(self, store_id: UUID):
        return await self.evidence_repo.get_repair_evidence_by_store_id(store_id)

    async def get_evidence_by_user(self, user_id: UUID):
        return await self.evidence_repo.get_repair_evidence_by_user_id(user_id)

    async def get_all_evidence(self):
        return await self.evidence_repo.get_all_repair_evidence()

    async def update_evidence(self, evidence: RepairEvidence) -> RepairEvidence:
        return await self.evidence_repo.update_repair_evidence(evidence)

    async def delete_evidence(self, repair_evidence_id: UUID) -> None:
        await self.evidence_repo.delete_repair_evidence(repair_evidence_id)