from typing import List
from uuid import UUID
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from app.domain.interfaces.i_repair_evidence_repository import IRepairEvidenceRepository
from app.domain.models.repair_evidence import RepairEvidence
from app.infrastructure.db.models.repair_evidence_db import RepairEvidenceModel

class RepairEvidenceRepository(IRepairEvidenceRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_appointment(self, appointment_id: UUID) -> List[RepairEvidence]:
        statement = select(RepairEvidenceModel).where(RepairEvidenceModel.appointment_id == appointment_id)
        result = await self.session.exec(statement)
        return [RepairEvidence(**obj.model_dump()) for obj in result.all()]

    async def create(self, evidence: RepairEvidence) -> RepairEvidence:
        db_obj = RepairEvidenceModel(**evidence.__dict__)
        self.session.add(db_obj)
        await self.session.commit()
        return evidence