# services/ingestion.py
from pathlib import Path
import hashlib
from ..llm import transcription, embeddings


def compute_file_hash(file_path: Path) -> str :
    with open(file_path,"rb") as f :
        content = f.read()
    return hashlib.sha256(content).hexdigest()
        
def ingest_file(file_path: Path) -> None:
    """Orchestre le pipeline complet pour un fichier audio."""
