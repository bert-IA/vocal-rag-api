# services/ingestion.py
from pathlib import Path
import hashlib
from sqlalchemy.orm import Session
from app.core.constants import AGE_GROUP_LABELS
from ..db.crud.vocal import get_by_hash, create
from ..db.models.vocal import Vocal
from ..llm.transcription import analyse_audio
from ..llm.embeddings import get_embedding
from mutagen import File


def compute_file_hash(file_path: Path) -> str:
    """
    Calcule le hash SHA-256 d'un fichier.

    Args:
        file_path (Path): Chemin du fichier à hasher.

    Returns:
        str: Hash hexadécimal du contenu du fichier.
    """
    with open(file_path, "rb") as f:
        content = f.read()
    return hashlib.sha256(content).hexdigest()


def parse_filename(file_path: Path) -> tuple[str, list[str] | None]:
    """
    Extrait l'audience et les tranches d'âge à partir du nom du fichier selon la convention :
    ADU_001, ENF_TOU_001, ENF_M11_001, ENF_M11_124_001, etc.

    Args:
        file_path (Path): Chemin du fichier à analyser.

    Returns:
        tuple[str, list[str] | None]:
            - audience ("adulte" ou "enfant" ou None)
            - liste des tranches d'âge explicites ou None
    """
    stem = file_path.stem
    parts = stem.split("_")
    audience = parts[0]
    if audience == "ADU":
        return "adulte", None
    elif audience == "ENF":
        tranches = parts[1:-1]
        return "enfant", [
            AGE_GROUP_LABELS.get(t, t) for t in tranches
        ] if tranches else None
    else:
        return None, None


def get_audio_duration(file_path: Path) -> int | None:
    audio = File(file_path)
    if audio is None:
        return None
    duration = audio.info.length
    return int(duration)


def ingest_file(file_path: Path, db: Session) -> bool:
    """
    Ingestion complète d'un fichier audio : hash, vérification, transcription, embedding et persistance en base.

    Args:
        file_path (Path): Chemin du fichier audio à traiter.
        db (Session): Session SQLAlchemy pour la base de données.

    Returns:
        bool: True si le fichier a été ingéré, False s'il était déjà présent.
    """
    file_hash = compute_file_hash(file_path)
    if get_by_hash(db, file_hash):
        return False

    audience, age_group = parse_filename(file_path)

    result = analyse_audio(file_path)
    transcription_text = result.transcription
    main_theme = result.main_theme
    sub_themes = result.sub_themes
    duration_seconds = get_audio_duration(file_path)

    embedding = get_embedding(transcription_text)

    vocal_file = Vocal(
        file_name=file_path.name,
        remote_url=str(file_path),
        duration_seconds=duration_seconds,
        transcription=transcription_text,
        embedding=embedding,
        file_hash=file_hash,
        audience=audience,
        main_theme=main_theme,
        sub_themes=sub_themes,
        age_group=age_group,
    )

    create(db, vocal_file)

    return True
