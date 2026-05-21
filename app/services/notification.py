from app.db.crud.demand import create_demand
from app.db.models.demand import Demand
from app.schemas.vocal_query import MissingResourceRequest
import logging
from sqlalchemy.orm import Session


logger = logging.getLogger(__name__)


def notify_admin(
    db: Session, missing_request: MissingResourceRequest, user_id: str | None = None
) -> None:
    demand = Demand(**missing_request.model_dump(), user_id=user_id)
    create_demand(db, demand)
    logger.info("Nouvelle demande de vocal manquant reçue")
    logger.info(f"Détail de la demande : {missing_request.model_dump_json()}")
