from sqlalchemy.orm import Session
from app.db.models.demand import Demand


def create_demand(db: Session, demand: Demand) -> Demand:
    db.add(demand)
    db.commit()
    db.refresh(demand)
    return demand
