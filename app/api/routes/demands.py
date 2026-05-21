from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models.demand import Demand, DemandStatus
from app.db.models.user import User
from app.api.dependencies import get_current_admin
from app.schemas.demand import DemandStatusUpdate


router = APIRouter()


@router.get("/")
def list_demands(
    status: DemandStatus | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    query = db.query(Demand)
    if status is not None:
        query = query.filter(Demand.status == status)
    return query.all()


@router.put("/{demand_id}")
def update_demand_status(
    demand_id: str,
    body: DemandStatusUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):

    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if demand is None:
        raise HTTPException(status_code=404, detail="Demande introuvable")
    demand.status = body.status
    db.commit()
    db.refresh(demand)
    return demand
