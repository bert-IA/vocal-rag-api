from pydantic import BaseModel
from app.db.models.demand import DemandStatus
from app.schemas.vocal_query import Audience


class DemandStatusUpdate(BaseModel):
    status: DemandStatus


class AcknowledgeRequest(BaseModel):
    demand_ids: list[str]
    user_id: str


class DemandCreate(BaseModel):
    original_question: str
    audience: Audience
    user_need: str
    age_group: str | None = None
    main_theme: str | None = None
    keywords: list[str] | None = None
    user_id: str | None = None
    reformulation: str | None = None
