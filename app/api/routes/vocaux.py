from fastapi import APIRouter
from app.schemas.vocal_query import VocalSearchRequest, VocalSearchResult
from app.services.search import format_vocal_search_response, search_vocaux
import logging

logger = logging.getLogger(__name__)


router = APIRouter()


@router.post("/search", response_model=VocalSearchResult)
def search_endpoint(request: VocalSearchRequest):
    logger.info(
        f"Recherche vocaux: audience={request.audience}, age_group={request.age_group}"
    )

    try:
        results = search_vocaux(request)
        logger.info(f"Recherche réussie: {len(results)} résultat(s) trouvé(s)")
    except ValueError as e:
        # Erreur métier (embedding, validation)
        logger.warning(f"Erreur métier lors de la recherche: {str(e)}")
        return VocalSearchResult(results=[], message=str(e), status="error")
    except Exception as e:
        # Erreur technique (DB, etc.)
        logger.error("Erreur technique lors de la recherche", exc_info=True)
        return VocalSearchResult(results=[], message="Erreur serveur", status="error")

    return format_vocal_search_response(results)
