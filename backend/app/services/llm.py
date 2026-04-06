from abc import ABC, abstractmethod
from pathlib import Path

from fastapi import HTTPException, status
from google.api_core import exceptions as google_api_exceptions
import google.generativeai as genai
from httpx import TimeoutException
from openai import APIError, OpenAI, RateLimitError

from app.config import get_settings


class LLMService(ABC):
    @abstractmethod
    def process_image(self, image_bytes: bytes) -> str:
        raise NotImplementedError


class OpenAIImageParser(LLMService):
    def __init__(self):
        settings = get_settings()
        if not settings.openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="OPENAI_API_KEY is not configured.",
            )
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.vision_model

    def process_image(self, image_bytes: bytes) -> str:
        encoded_image = base64.b64encode(image_bytes).decode("utf-8")
        prompt = (
            "Extract all readable text from this image. "
            "Return only the recognized text with line breaks preserved."
        )

        try:
            if hasattr(self.client, "responses"):
                response = self.client.responses.create(
                    model=self.model,
                    input=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "input_text", "text": prompt},
                                {
                                    "type": "input_image",
                                    "image_url": f"data:image/png;base64,{encoded_image}",
                                },
                            ],
                        }
                    ],
                )
                return (response.output_text or "").strip()

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{encoded_image}"
                                },
                            },
                        ],
                    }
                ],
            )
            content = response.choices[0].message.content
            if isinstance(content, str):
                return content.strip()
            return ""
        except TimeoutException as exc:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="The vision model timed out while parsing the image. Please try again.",
            ) from exc
        except RateLimitError as exc:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=(
                    "OpenAI quota exceeded. Check API billing, usage limits, "
                    "or use a different API key."
                ),
            ) from exc
        except APIError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="OpenAI request failed while processing the image.",
            ) from exc


class MockImageParser(LLMService):
    def process_image(self, image_bytes: bytes) -> str:
        return (
            "[Mock OCR Output]\n"
            f"Received image bytes: {len(image_bytes)}\n"
            "OpenAI parsing is disabled in mock mode."
        )


class GeminiImageParser(LLMService):
    def __init__(self):
        settings = get_settings()
        if not settings.gemini_api_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="GEMINI_API_KEY is not configured.",
            )
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)

    def process_image(self, image_bytes: bytes) -> str:
        prompt = (
            "Extract all readable text from this image. "
            "Return only the recognized text with line breaks preserved."
        )
        content = {
            "parts": [
                {"text": prompt},
                {
                    "inline_data": {
                        "mime_type": "image/png",
                        "data": image_bytes,
                    }
                },
            ]
        }

        try:
            response = self.model.generate_content(content)
            return (response.text or "").strip()
        except google_api_exceptions.DeadlineExceeded as exc:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="Gemini took too long to parse the image. Please try again.",
            ) from exc
        except google_api_exceptions.ResourceExhausted as exc:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=(
                    "Gemini quota exceeded. Check API billing, usage limits, "
                    "or rotate to a different API key."
                ),
            ) from exc
        except google_api_exceptions.GoogleAPICallError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Gemini request failed while processing the image.",
            ) from exc


def build_llm_service() -> LLMService:
    settings = get_settings()
    if settings.llm_provider.lower() == "mock":
        return MockImageParser()
    if settings.llm_provider.lower().startswith("gemini"):
        return GeminiImageParser()
    return OpenAIImageParser()


class ImageParsingOrchestrator:
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service

    def parse_file(self, file_path: Path) -> str:
        image_bytes = file_path.read_bytes()
        parsed_text = self.llm_service.process_image(image_bytes)
        if not parsed_text:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No text could be extracted from the image.",
            )
        return parsed_text
