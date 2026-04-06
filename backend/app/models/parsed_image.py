from datetime import datetime, timezone
from typing import ClassVar, Optional
from uuid import UUID, uuid4

from sqlalchemy import Column, String, Text
from sqlmodel import Field, SQLModel


class ParsedImageEntity(SQLModel, table=True):
    __tablename__: ClassVar[str] = "parsed_images"

    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    original_filename: Optional[str] = Field(
        default=None,
        max_length=255,
        sa_column=Column("original_filename", String(255), nullable=True),
    )
    image_text: Optional[str] = Field(
        default=None,
        sa_column=Column("parsed_text", Text, nullable=True),
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False,
    )
