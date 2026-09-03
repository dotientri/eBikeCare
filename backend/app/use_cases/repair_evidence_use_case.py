from app.domain.models.repair_evidence import RepairEvidence
from app.domain.interfaces.i_repair_evidence_repository import IRepairEvidenceRepository
from app.presentation.schemas.repair_evidence_schema import RepairEvidenceCreate
from uuid import uuid4, UUID
from datetime import datetime
from typing import List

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
            uploaded_at=datetime.utcnow()
        )
        return await self.evidence_repo.create(evidence)

    async def get_evidence_for_appointment(self, appointment_id: UUID) -> List[RepairEvidence]:
        return await self.evidence_repo.get_by_appointment(appointment_id)