from typing import Sequence

from sqlmodel import Session, select

from app.models.parsed_image import ParsedImageEntity


class ParsedImageRepo:
    def __init__(self, session: Session):
        self.session = session

    def create(
        self,
        image_text: str | None,
        original_filename: str | None = None,
    ) -> ParsedImageEntity:
        entity = ParsedImageEntity(
            image_text=image_text,
            original_filename=original_filename,
        )
        self.session.add(entity)
        self.session.flush()
        self.session.refresh(entity)
        return entity

    def list_recent(self, limit: int = 25) -> Sequence[ParsedImageEntity]:
        statement = (
            select(ParsedImageEntity)
            .order_by(ParsedImageEntity.created_at.desc())
            .limit(limit)
        )
        return self.session.exec(statement).all()
