from fastapi import APIRouter, Depends, File, UploadFile
from sqlmodel import Session

from app.database import get_session
from app.repositories.parsed_image_repo import ParsedImageRepo
from app.schemas import (
    ParseFileRequest,
    ParseFileResponse,
    ParseFilesRequest,
    ParseFilesResponse,
    ParsedImageRead,
)
from app.services.filesystem import FileStorageService
from app.services.llm import build_llm_service
from app.services.parse_service import ParseImageService


router = APIRouter(prefix="/images", tags=["images"])


@router.post("/parse-file", response_model=ParseFileResponse)
def parse_text_of_file(
    payload: ParseFileRequest,
    session: Session = Depends(get_session),
):
    service = ParseImageService(session, build_llm_service())
    image = service.parse_and_store(payload.file_path)
    return ParseFileResponse(
        image=ParsedImageRead.model_validate(image),
        extracted_text=image.image_text or "",
    )


@router.post("/parse-files", response_model=ParseFilesResponse)
def parse_text_of_files(
    payload: ParseFilesRequest,
    session: Session = Depends(get_session),
):
    service = ParseImageService(session, build_llm_service())
    images = service.parse_many_and_store(payload.file_paths)
    return ParseFilesResponse(
        images=[ParsedImageRead.model_validate(image) for image in images]
    )


@router.post("/upload", response_model=ParseFileResponse)
async def upload_and_parse_image(
    file: UploadFile = File(...),
    session: Session = Depends(get_session),
):
    storage = FileStorageService()
    service = ParseImageService(session, build_llm_service())

    stored_path = await storage.save_upload(file)
    image = service.create_from_stored_file(stored_path, original_filename=file.filename)
    return ParseFileResponse(
        image=ParsedImageRead.model_validate(image),
        extracted_text=image.image_text or "",
    )


@router.get("", response_model=list[ParsedImageRead])
def list_recent_images(session: Session = Depends(get_session)):
    repo = ParsedImageRepo(session)
    return [ParsedImageRead.model_validate(item) for item in repo.list_recent()]
