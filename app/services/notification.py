from app.schemas.vocal_query import MissingResourceRequest
import logging

logger = logging.getLogger(__name__)


def notify_admin(missing_request: MissingResourceRequest) -> None:
    logger.info("Nouvelle demande de vocal manquant reçue")
    logger.info(f"Détail de la demande : {missing_request.model_dump_json()}")
