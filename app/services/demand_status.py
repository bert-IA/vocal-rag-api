from ..db.crud.demand import get_pending_notifications, mark_demands_notified
from sqlalchemy.orm import Session
from app.db.models.demand import Demand


def get_user_pending_notifications(db: Session, user_id: str) -> list[Demand]:
    return get_pending_notifications(db, user_id)


def acknowledge_notifications(db: Session, demand_ids: list[str], user_id: str) -> None:
    mark_demands_notified(db, demand_ids, user_id)
