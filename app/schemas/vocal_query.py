from typing import Optional
from pydantic import BaseModel


class VocalSearchRequest(BaseModel):
    question: str
    audience: str
    age_group: Optional[str] = None
    max_distance: float = 0.5  # valeur par défaut
    limit: int = 2


class VocalSearchResult(BaseModel):
    pass
