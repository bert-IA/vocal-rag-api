from sqlalchemy.orm import Session
from app.db.models.demand import Demand


def create_demand(db: Session, demand: Demand) -> Demand:
    db.add(demand)
    db.commit()
    db.refresh(demand)
    return demand


def get_pending_notifications(db: Session, user_id: str) -> list[Demand]:
    demands = (
        db.query(Demand)
        .filter(
            Demand.status == "processed",
            Demand.notified.is_(False),
            Demand.user_id == user_id,
        )
        .all()
    )

    return demands


def mark_demands_notified(db: Session, demand_ids: list[str], user_id: str) -> None:
    demands = (
        db.query(Demand)
        .filter(
            Demand.id.in_(demand_ids),
            Demand.user_id == user_id,
            Demand.notified.is_(False),
        )
        .all()
    )
    for demand in demands:
        demand.notified = True
    db.commit()
