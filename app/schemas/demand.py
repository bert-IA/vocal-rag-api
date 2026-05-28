from pydantic import BaseModel
from app.db.models.demand import DemandStatus


class DemandStatusUpdate(BaseModel):
    status: DemandStatus


class AcknowledgeRequest(BaseModel):
    demand_ids: list[str]
    user_id: str
