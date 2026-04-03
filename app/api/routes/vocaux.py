from app.services.rag import generate_rag_response
from sqlalchemy.orm import Session
from app.db.session import get_db
from fastapi import APIRouter, Depends
from app.schemas.vocal_query import VocalSearchRequest, VocalSearchResult
import logging

logger = logging.getLogger(__name__)


router = APIRouter()


@router.post("/search", response_model=VocalSearchResult)
def search_endpoint(request: VocalSearchRequest, db: Session = Depends(get_db)):
    logger.info(
        f"Recherche vocaux: audience={request.audience}, age_group={request.age_group}"
    )

    try:
        return generate_rag_response(request, db)
    except ValueError as e:
        # Erreur métier (embedding, validation)
        logger.warning(f"Erreur métier lors de la recherche: {str(e)}")
        return VocalSearchResult(results=[], message=str(e), status="error")
    except Exception as e:
        # Erreur technique (DB, etc.)
        logger.error("Erreur technique lors de la recherche", exc_info=True)
        return VocalSearchResult(results=[], message="Erreur serveur", status="error")
