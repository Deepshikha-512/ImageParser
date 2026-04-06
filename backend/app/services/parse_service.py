from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from sqlmodel import Session

from app.config import get_settings
from app.repositories.parsed_image_repo import ParsedImageRepo
from app.services.filesystem import FileStorageService
from app.services.llm import ImageParsingOrchestrator, LLMService
from app.services.transaction import transactional


class ParseImageService:
    def __init__(self, session: Session, llm_service: LLMService):
        self.session = session
        self.repo = ParsedImageRepo(session)
        self.storage = FileStorageService()
        self.parser = ImageParsingOrchestrator(llm_service)
        self.settings = get_settings()

    @transactional
    def parse_and_store(self, file_path: str):
        resolved_path = self.storage.resolve_file_path(file_path)
        extracted_text = self.parser.parse_file(resolved_path)
        return self.repo.create(
            extracted_text,
            original_filename=resolved_path.name,
        )

    @transactional
    def create_from_stored_file(
        self, stored_path: Path, original_filename: str | None = None
    ):
        extracted_text = self.parser.parse_file(stored_path)
        return self.repo.create(
            extracted_text,
            original_filename=original_filename or stored_path.name,
        )

    @transactional
    def parse_many_and_store(self, file_paths: list[str]):
        resolved_paths = [self.storage.resolve_file_path(file_path) for file_path in file_paths]
        worker_count = min(self.settings.parse_workers, len(resolved_paths))
        with ThreadPoolExecutor(max_workers=worker_count) as executor:
            extracted_texts = list(executor.map(self.parser.parse_file, resolved_paths))

        return [
            self.repo.create(text, original_filename=path.name)
            for path, text in zip(resolved_paths, extracted_texts, strict=True)
        ]
