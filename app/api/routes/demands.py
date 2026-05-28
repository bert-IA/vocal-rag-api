from app.services.demand_status import (
    acknowledge_notifications,
    get_user_pending_notifications,
)
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models.demand import Demand, DemandStatus
from app.db.models.user import User
from app.api.dependencies import get_current_admin
from app.schemas.demand import AcknowledgeRequest, DemandStatusUpdate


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


@router.put("/acknowledge", status_code=204)
def acknowledge_user_notifications(
    body: AcknowledgeRequest, db: Session = Depends(get_db)
):
    acknowledge_notifications(db, body.demand_ids, body.user_id)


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


@router.get("/pending-notifications")
def get_pending_notification(user_id: str, db: Session = Depends(get_db)):
    return get_user_pending_notifications(db, user_id)
