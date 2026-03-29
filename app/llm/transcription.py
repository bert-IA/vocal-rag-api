from pathlib import Path
import json
from app.schemas.audio_analysis import AudioAnalysisResult
from .client import client
from app.core.config import settings
from google.genai import types


def analyse_audio(file_path: Path) -> AudioAnalysisResult:
    """
    fait la transcription d'un audio  sous forme de texte et extrait les métadonnées

    Args:
        file_path (Path): chemin du fichier audio

    Returns:
        AudioAnalysisResult: transcription texte et métadonnées du texte (thème sous_thèmes)...
    """

    with open(file_path, "rb") as f:
        audio_bytes = f.read()

    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=[
            types.Part.from_bytes(data=audio_bytes, mime_type="audio/mp4"),
            """Transcris cet audio en français en étant conscis et retourne un JSON avec :
                - "transcription" : le texte complet
                - "main_theme"  : le thème principal (une phrase synthétique) facilement utilisable pour un RAG
                - "sub_themes" : liste des sous-thèmes abordés précis sous forme phrase courte assez gérérique et facilement utilisable par un RAG : "
                repondre à un message insultant ", "défin" utilse pour un RAG\q
            """,
        ],
    )
    text = response.text.strip()
    if not text:
        raise ValueError(f"Réponse vide de Gemini pour {file_path.name}")

    start = text.find("{")
    end = text.rfind("}") + 1
    data = json.loads(text[start:end])
    return AudioAnalysisResult(**data)
