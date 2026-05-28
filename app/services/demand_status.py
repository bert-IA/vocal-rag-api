from ..db.crud.demand import (
    get_demands,
    get_pending_notifications,
    mark_demands_notified,
    update_demand_status,
)
from sqlalchemy.orm import Session
from app.db.models.demand import Demand, DemandStatus


def get_user_pending_notifications(db: Session, user_id: str) -> list[Demand]:
    return get_pending_notifications(db, user_id)


def acknowledge_notifications(db: Session, demand_ids: list[str], user_id: str) -> None:
    mark_demands_notified(db, demand_ids, user_id)


def get_demands_by_status(
    db: Session, status: DemandStatus | None = None
) -> list[Demand]:
    return get_demands(db, status)


def set_demand_status(
    db: Session, demand_id: str, new_status: DemandStatus
) -> Demand | None:
    return update_demand_status(db, demand_id, new_status)
