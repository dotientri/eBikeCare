from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.dependencies import (
    ensure_appointment_access,
    ensure_store_access,
    get_current_user,
    require_admin,
    require_support_staff,
)
from app.database.models.user_db import UserModel
from app.database.session import get_session
from app.repositories.repair_evidence_repo import RepairEvidenceRepository
from app.schemas.repair_evidence_schema import (
    RepairEvidenceCreate,
    RepairEvidenceResponse,
)
from app.services.file_storage import ImageStorage
from app.services.repair_evidence_service import RepairEvidenceService

router = APIRouter(prefix="/repair-evidences", tags=["Repair Evidences"])
image_storage = ImageStorage()


def get_repair_evidence_service(
    session: AsyncSession = Depends(get_session),
) -> RepairEvidenceService:
    return RepairEvidenceService(RepairEvidenceRepository(session))


@router.get("/", response_model=List[RepairEvidenceResponse])
async def get_all_repair_evidences(
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    _: UserModel = Depends(require_admin),
):
    return await service.get_all_evidence()


@router.post("/upload", response_model=RepairEvidenceResponse)
async def upload_repair_evidence(
    appointment_id: UUID = Form(...),
    part_name: str = Form(..., max_length=100),
    image: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    current_user: UserModel = Depends(require_support_staff),
):
    await ensure_appointment_access(session, current_user, appointment_id)
    photo_url = await image_storage.save_evidence_image(image)
    try:
        data = RepairEvidenceCreate(
            appointment_id=appointment_id,
            part_name=part_name,
            photo_url=photo_url,
            uploaded_by=current_user.id,
        )
        return await service.upload_evidence(data)
    except Exception:
        await image_storage.delete(photo_url)
        raise


@router.get("/appointment/{appointment_id}", response_model=List[RepairEvidenceResponse])
async def get_repair_evidence_for_appointment(
    appointment_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    current_user: UserModel = Depends(get_current_user),
):
    await ensure_appointment_access(session, current_user, appointment_id)
    return await service.get_evidence_for_appointment(appointment_id)


@router.get("/store/{store_id}", response_model=List[RepairEvidenceResponse])
async def get_repair_evidence_by_store(
    store_id: UUID,
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    current_user: UserModel = Depends(get_current_user),
):
    ensure_store_access(current_user, store_id)
    return await service.get_evidence_by_store(store_id)


@router.get("/user/{user_id}", response_model=List[RepairEvidenceResponse])
async def get_repair_evidence_by_user(
    user_id: UUID,
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    current_user: UserModel = Depends(get_current_user),
):
    if current_user.id != user_id and current_user.role.lower() != "admin":
        raise HTTPException(status_code=403, detail="owner_access_required")
    return await service.get_evidence_by_user(user_id)


@router.get("/{repair_evidence_id}", response_model=RepairEvidenceResponse)
async def get_repair_evidence_by_id(
    repair_evidence_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    current_user: UserModel = Depends(get_current_user),
):
    evidence = await service.get_evidence_by_id(repair_evidence_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="repair_evidence_not_found")
    await ensure_appointment_access(session, current_user, evidence.appointment_id)
    return evidence


@router.post("/", response_model=RepairEvidenceResponse)
async def create_repair_evidence(
    data: RepairEvidenceCreate,
    session: AsyncSession = Depends(get_session),
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    current_user: UserModel = Depends(require_support_staff),
):
    await ensure_appointment_access(session, current_user, data.appointment_id)
    data.uploaded_by = current_user.id
    return await service.upload_evidence(data)


@router.put("/{repair_evidence_id}", response_model=RepairEvidenceResponse)
async def update_repair_evidence(
    repair_evidence_id: UUID,
    data: RepairEvidenceCreate,
    session: AsyncSession = Depends(get_session),
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    current_user: UserModel = Depends(require_support_staff),
):
    evidence = await service.get_evidence_by_id(repair_evidence_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="repair_evidence_not_found")
    await ensure_appointment_access(session, current_user, evidence.appointment_id)
    await ensure_appointment_access(session, current_user, data.appointment_id)
    evidence.appointment_id = data.appointment_id
    evidence.part_name = data.part_name
    evidence.photo_url = data.photo_url
    return await service.update_evidence(evidence)


@router.delete("/{repair_evidence_id}")
async def delete_repair_evidence(
    repair_evidence_id: UUID,
    session: AsyncSession = Depends(get_session),
    service: RepairEvidenceService = Depends(get_repair_evidence_service),
    current_user: UserModel = Depends(require_support_staff),
):
    evidence = await service.get_evidence_by_id(repair_evidence_id)
    if not evidence:
        raise HTTPException(status_code=404, detail="repair_evidence_not_found")
    await ensure_appointment_access(session, current_user, evidence.appointment_id)
    await service.delete_evidence(repair_evidence_id)
    await image_storage.delete(evidence.photo_url)
    return {"detail": "deleted"}
