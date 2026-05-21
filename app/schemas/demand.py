from pydantic import BaseModel
from app.db.models.demand import DemandStatus


class DemandStatusUpdate(BaseModel):
    status: DemandStatus
