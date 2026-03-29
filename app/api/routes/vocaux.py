from fastapi import APIRouter
from app.schemas.vocal_query import VocalSearchRequest
from app.services.search import search_vocaux

router = APIRouter()


@router.post("/vocaux/search")
def search_vocaux_route(request: VocalSearchRequest):
    return search_vocaux(request)
