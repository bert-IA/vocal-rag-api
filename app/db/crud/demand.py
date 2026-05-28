from sqlalchemy.orm import Session
from app.db.models.demand import Demand, DemandStatus


def create_demand(db: Session, demand: Demand) -> Demand:
    db.add(demand)
    db.commit()
    db.refresh(demand)
    return demand


def get_demands(db: Session, status: DemandStatus | None = None) -> list[Demand]:
    query = db.query(Demand)
    if status is not None:
        query = query.filter(Demand.status == status)
    return query.all()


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


def update_demand_status(
    db: Session, demand_id: str, new_status: DemandStatus
) -> Demand | None:
    demand = db.query(Demand).filter(Demand.id == demand_id).first()
    if demand is None:
        return None
    demand.status = new_status
    db.commit()
    db.refresh(demand)
    return demand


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
