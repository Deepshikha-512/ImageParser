from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ParseFileRequest(BaseModel):
    file_path: str = Field(..., description="Absolute or configured storage-relative path")


class ParseFilesRequest(BaseModel):
    file_paths: list[str] = Field(
        ..., min_length=1, description="List of image paths to parse in parallel"
    )


class ParsedImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    original_filename: str | None
    image_text: str | None
    created_at: datetime


class ParseFileResponse(BaseModel):
    image: ParsedImageRead
    extracted_text: str


class ParseFilesResponse(BaseModel):
    images: list[ParsedImageRead]
