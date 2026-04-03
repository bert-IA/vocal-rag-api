from .client import client
from app.core.config import settings


def generate_response(prompt: str) -> str:
    response = client.models.generate_content(
        model=settings.gemini_model, contents=[prompt]
    )
    return response.text.strip()
