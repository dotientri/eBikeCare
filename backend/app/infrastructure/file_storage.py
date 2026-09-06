import asyncio
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.infrastructure.config import MAX_IMAGE_SIZE_BYTES, UPLOAD_DIR


ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}


class ImageStorage:
    def __init__(self, root: Path = UPLOAD_DIR):
        self.root = root
        self.evidence_dir = root / "repair-evidence"
        self.evidence_dir.mkdir(parents=True, exist_ok=True)

    async def save_evidence_image(self, image: UploadFile) -> str:
        extension = ALLOWED_IMAGE_TYPES.get(image.content_type or "")
        if not extension:
            raise ValueError("unsupported_image_type")

        filename = f"{uuid4().hex}{extension}"
        destination = self.evidence_dir / filename
        total_size = 0

        try:
            with destination.open("wb") as output:
                while chunk := await image.read(1024 * 1024):
                    total_size += len(chunk)
                    if total_size > MAX_IMAGE_SIZE_BYTES:
                        raise ValueError("image_too_large")
                    output.write(chunk)
        except Exception:
            destination.unlink(missing_ok=True)
            raise
        finally:
            await image.close()

        return f"/media/repair-evidence/{filename}"

    async def delete(self, photo_url: str) -> None:
        prefix = "/media/repair-evidence/"
        if not photo_url.startswith(prefix):
            return
        filename = Path(photo_url.removeprefix(prefix)).name
        target = self.evidence_dir / filename
        await asyncio.to_thread(target.unlink, missing_ok=True)