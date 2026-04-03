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
            types.Part.from_bytes(data=audio_bytes, mime_type="audio/mpeg"),
            """Transcris cet audio en français de façon précise et extrait ensuite les données suivantes :
                - "transcription" : le texte complet en français
                - "main_theme" : une phrase synthétique du contenu, utile pour la recherche RAG (ex : "réagir face à un message insultant reçu sur les réseaux sociaux")
                - "sub_themes" : une liste de 2 à 5 phrases courtes, génériques, représentant les sous-sujets abordés — chacune doit pouvoir matcher une question utilisateur future
                Retourne un JSON exclusivement en suivant l'exemple suivant :
                {
                "transcription": "Quand tu reçois un message qui te blesse ou qui te met en colère, la première chose à faire c'est de ne pas répondre tout de suite. Prends le temps de respirer, de te calmer...",
                "main_theme": "prendre du recul avant de répondre à un message blessant reçu en ligne",
                "sub_themes": [
                    "gérer ses émotions face à un message négatif",
                    "éviter de répondre sous le coup de la colère",
                    "demander de l'aide à un adulte de confiance",
                    "comprendre que certains messages sont intentionnellement blessants"
                ]
                }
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
