import logging
import time
from app.db.session import SessionLocal
from app.services.ingestion import ingest_file
from app.storage.local import list_files

logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
db = SessionLocal()

try:
    for file_path in list_files():
        logger.info(f"traitement du fichier {file_path.name}")
        if not ingest_file(file_path, db):
            logger.warning(f"(✗ {file_path.name} déjà en base, ignoré\n)")
        else:
            logger.info(f"(✓ {file_path.name} traité)\n")
            time.sleep(5)
except Exception as e:
    logger.error(f"Erreur : {e}")
finally:
    db.close()
