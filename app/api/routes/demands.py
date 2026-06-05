from app.services.demand_status import (
    acknowledge_notifications,
    get_user_pending_notifications,
    set_demand_status,
    get_demands_by_status,
)
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models.demand import DemandStatus, Demand
from app.db.models.user import User
from app.db.crud.demand import create_demand
from app.api.dependencies import get_current_admin
from app.schemas.demand import AcknowledgeRequest, DemandStatusUpdate, DemandCreate


router = APIRouter()


@router.get("/")
def list_demands(
    status: DemandStatus | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    return get_demands_by_status(db, status)


@router.put("/acknowledge", status_code=204)
def acknowledge_user_notifications(
    body: AcknowledgeRequest, db: Session = Depends(get_db)
):
    acknowledge_notifications(db, body.demand_ids, body.user_id)


@router.post("/", status_code=201)
def createDemand(body: DemandCreate, db: Session = Depends(get_db)):

    demand = Demand(**body.model_dump())

    return create_demand(db, demand)


@router.put("/{demand_id}")
def update_demand_status(
    demand_id: str,
    body: DemandStatusUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    demand = set_demand_status(db, demand_id, body.status)
    if demand is None:
        raise HTTPException(status_code=404, detail="Demande introuvable")
    return demand


@router.get("/pending-notifications")
def get_pending_notification(user_id: str, db: Session = Depends(get_db)):
    return get_user_pending_notifications(db, user_id)
