from typing import List, Optional
from uuid import UUID

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.domain.interfaces.i_repair_evidence_repository import IRepairEvidenceRepository
from app.domain.models.repair_evidence import RepairEvidence
from app.infrastructure.db.models.appointment_db import AppointmentModel
from app.infrastructure.db.models.repair_evidence_db import RepairEvidenceModel


class RepairEvidenceRepository(IRepairEvidenceRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(item: RepairEvidenceModel) -> RepairEvidence:
        return RepairEvidence(**item.model_dump())

    async def get_repair_evidence_by_appointment_id(self, appointment_id: UUID) -> List[RepairEvidence]:
        result = await self.session.exec(select(RepairEvidenceModel).where(RepairEvidenceModel.appointment_id == appointment_id))
        return [self._to_domain(item) for item in result.all()]

    async def get_repair_evidence_by_id(self, repair_evidence_id: UUID) -> Optional[RepairEvidence]:
        item = await self.session.get(RepairEvidenceModel, repair_evidence_id)
        return self._to_domain(item) if item else None

    async def get_repair_evidence_by_store_id(self, store_id: UUID) -> List[RepairEvidence]:
        result = await self.session.exec(select(RepairEvidenceModel))
        evidence = []
        for item in result.all():
            appointment = await self.session.get(AppointmentModel, item.appointment_id)
            if appointment and appointment.store_id == store_id:
                evidence.append(self._to_domain(item))
        return evidence

    async def get_repair_evidence_by_user_id(self, user_id: UUID) -> List[RepairEvidence]:
        result = await self.session.exec(select(RepairEvidenceModel).where(RepairEvidenceModel.uploaded_by == user_id))
        return [self._to_domain(item) for item in result.all()]

    async def get_all_repair_evidence(self) -> List[RepairEvidence]:
        result = await self.session.exec(select(RepairEvidenceModel))
        return [self._to_domain(item) for item in result.all()]

    async def create_repair_evidence(self, repair_evidence: RepairEvidence) -> RepairEvidence:
        item = RepairEvidenceModel(**repair_evidence.__dict__)
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def update_repair_evidence(self, repair_evidence: RepairEvidence) -> RepairEvidence:
        item = await self.session.get(RepairEvidenceModel, repair_evidence.id)
        if not item:
            raise ValueError("repair_evidence_not_found")
        item.appointment_id = repair_evidence.appointment_id
        item.part_name = repair_evidence.part_name
        item.photo_url = repair_evidence.photo_url
        item.uploaded_by = repair_evidence.uploaded_by
        item.uploaded_at = repair_evidence.uploaded_at
        await self.session.commit()
        await self.session.refresh(item)
        return self._to_domain(item)

    async def delete_repair_evidence(self, repair_evidence_id: UUID) -> None:
        item = await self.session.get(RepairEvidenceModel, repair_evidence_id)
        if item:
            await self.session.delete(item)
            await self.session.commit()

    async def get_by_appointment(self, appointment_id: UUID) -> List[RepairEvidence]:
        return await self.get_repair_evidence_by_appointment_id(appointment_id)

    async def create(self, evidence: RepairEvidence) -> RepairEvidence:
        return await self.create_repair_evidence(evidence)