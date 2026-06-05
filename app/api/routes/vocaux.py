from app.services.rag import generate_rag_response
from app.services.structuration_demand import structure_missing_request
from sqlalchemy.orm import Session
from app.db.session import get_db
from typing import Optional
from app.core.config import settings
from fastapi import APIRouter, Depends, HTTPException, Header
from app.schemas.vocal_query import (
    MissingResourceRequest,
    VocalSearchRequest,
    VocalSearchResult,
)
from jose import jwt, JWTError
from app.core.security import ALGORITHM
import logging

logger = logging.getLogger(__name__)


router = APIRouter()


@router.post("/search", response_model=VocalSearchResult)
def search_endpoint(
    request: VocalSearchRequest,
    db: Session = Depends(get_db),
    x_service_token: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
):
    logger.info(
        f"Recherche vocaux: audience={request.audience}, age_group={request.age_group}"
    )
    if settings.service_token:
        if x_service_token == settings.service_token:
            pass
        elif authorization and authorization.startswith("Bearer"):
            token = authorization.removeprefix("Bearer ")
            try:
                jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
            except JWTError:
                raise HTTPException(status_code=403, detail="Token JWT invalide")
        else:
            raise HTTPException(403, "Auth requise")
    try:
        return generate_rag_response(request, db)
    except ValueError as e:
        # Erreur métier (embedding, validation)
        logger.warning(f"Erreur métier lors de la recherche: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Erreur technique (DB, etc.)
        logger.error("Erreur technique lors de la recherche", exc_info=True)
        raise HTTPException(status_code=500, detail="Erreur serveur")


@router.post("/structure-demand", response_model=MissingResourceRequest)
def structure_demand(
    request: VocalSearchRequest,
    x_service_token: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
):
    if settings.service_token:
        if x_service_token == settings.service_token:
            pass
        elif authorization and authorization.startswith("Bearer"):
            token = authorization.removeprefix("Bearer ")
            try:
                jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
            except JWTError:
                raise HTTPException(status_code=403, detail="Token JWT invalide")
        else:
            raise HTTPException(403, "Auth requise")
    try:
        return structure_missing_request(request)
    except ValueError as e:
        logger.warning(f"Erreur métier lors de la formulation de la demande: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(
            "Erreur technique lors de la formulation de la demande", exc_info=True
        )
        raise HTTPException(status_code=500, detail="Erreur serveur")
