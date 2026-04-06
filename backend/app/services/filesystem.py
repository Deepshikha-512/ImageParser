from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status

from app.config import get_settings


class FileStorageService:
    def __init__(self):
        self.settings = get_settings()

    def resolve_file_path(self, file_path: str) -> Path:
        candidate = Path(file_path)
        if not candidate.is_absolute():
            candidate = self.settings.upload_dir / candidate

        resolved = candidate.resolve()
        if not resolved.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"File not found: {resolved}",
            )
        return resolved

    async def save_upload(self, upload: UploadFile) -> Path:
        if self.settings.storage_mode.lower() != "local":
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail="Only local storage is implemented in this scaffold.",
            )

        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported image type.",
            )

        contents = await upload.read()
        size_limit = self.settings.max_upload_size_mb * 1024 * 1024
        if len(contents) > size_limit:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File exceeds {self.settings.max_upload_size_mb} MB limit.",
            )

        destination = self.settings.upload_dir / f"{uuid4()}{suffix}"
        destination.write_bytes(contents)
        return destination
