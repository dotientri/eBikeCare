from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import List

from app.infrastructure.db.session import get_session
from app.infrastructure.repositories.repair_evidence_repo import RepairEvidenceRepository
from app.presentation.schemas.repair_evidence_schema import RepairEvidenceCreate, RepairEvidenceResponse
from app.use_cases.repair_evidence_use_case import RepairEvidenceUseCase
from app.infrastructure.file_storage import ImageStorage

router = APIRouter(prefix="/repair-evidences", tags=["Repair Evidences"])
image_storage = ImageStorage()


def get_repair_evidence_use_case(session: AsyncSession = Depends(get_session)) -> RepairEvidenceUseCase:
    return RepairEvidenceUseCase(RepairEvidenceRepository(session))


@router.get("/", response_model=List[RepairEvidenceResponse])
async def get_all_repair_evidences(use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case)):
    return await use_case.get_all_evidence()


@router.post("/upload", response_model=RepairEvidenceResponse)
async def upload_repair_evidence(
    appointment_id: UUID = Form(...),
    part_name: str = Form(..., max_length=100),
    image: UploadFile = File(...),
    uploaded_by: UUID | None = Form(default=None),
    use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case),
):
    photo_url = await image_storage.save_evidence_image(image)
    try:
        data = RepairEvidenceCreate(
            appointment_id=appointment_id,
            part_name=part_name,
            photo_url=photo_url,
            uploaded_by=uploaded_by,
        )
        return await use_case.upload_evidence(data)
    except Exception:
        await image_storage.delete(photo_url)
        raise


@router.get("/{repair_evidence_id}", response_model=RepairEvidenceResponse)
async def get_repair_evidence_by_id(repair_evidence_id: UUID, use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case)):
    evidence = await use_case.get_evidence_by_id(repair_evidence_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="repair_evidence_not_found")
    return evidence


@router.get("/appointment/{appointment_id}", response_model=List[RepairEvidenceResponse])
async def get_repair_evidence_for_appointment(appointment_id: UUID, use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case)):
    return await use_case.get_evidence_for_appointment(appointment_id)


@router.get("/store/{store_id}", response_model=List[RepairEvidenceResponse])
async def get_repair_evidence_by_store(store_id: UUID, use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case)):
    return await use_case.get_evidence_by_store(store_id)


@router.get("/user/{user_id}", response_model=List[RepairEvidenceResponse])
async def get_repair_evidence_by_user(user_id: UUID, use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case)):
    return await use_case.get_evidence_by_user(user_id)


@router.post("/", response_model=RepairEvidenceResponse)
async def create_repair_evidence(data: RepairEvidenceCreate, use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case)):
    return await use_case.upload_evidence(data)


@router.put("/{repair_evidence_id}", response_model=RepairEvidenceResponse)
async def update_repair_evidence(repair_evidence_id: UUID, data: RepairEvidenceCreate, use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case)):
    evidence = await use_case.get_evidence_by_id(repair_evidence_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="repair_evidence_not_found")
    evidence.appointment_id = data.appointment_id
    evidence.part_name = data.part_name
    evidence.photo_url = data.photo_url
    evidence.uploaded_by = data.uploaded_by
    return await use_case.update_evidence(evidence)


@router.delete("/{repair_evidence_id}")
async def delete_repair_evidence(repair_evidence_id: UUID, use_case: RepairEvidenceUseCase = Depends(get_repair_evidence_use_case)):
    evidence = await use_case.get_evidence_by_id(repair_evidence_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="repair_evidence_not_found")
    await use_case.delete_evidence(repair_evidence_id)
    await image_storage.delete(evidence.photo_url)
    return {"detail": "deleted"}
