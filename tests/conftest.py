from app.db.models.demand import Demand
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import SessionLocal
from app.db.models.user import User
from app.core.security import hash_password


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture  # dit à pytest : cette fonction est une fixture
def admin_user():
    db = SessionLocal()  # ouvre une connexion à la base
    try:
        user = User(  # crée l'objet User EN MÉMOIRE uniquement
            email="essaitest@gmail.com", hashed_password=hash_password("motdepassetest")
        )
        db.add(user)  # prépare l'insertion (toujours en mémoire)
        db.commit()  # ENVOIE le INSERT à PostgreSQL — le user existe en base
        db.refresh(
            user
        )  # relit le user depuis la base (récupère l'id et created_at générés)

        yield user  # ← PAUSE : donne le user au test. Le test s'exécute ici.

        db.delete(user)  # reprend après le test : prépare la suppression
        db.commit()  # ENVOIE le DELETE à PostgreSQL
    finally:
        db.close()  # ferme la connexion, même si une erreur a eu lieu


@pytest.fixture
def pending_demand():
    db = SessionLocal()
    try:
        demand = Demand(
            original_question="je veux savoir comment réagir face à des insultes sur tiktok",
            status="processed",
            notified=False,
            user_id="test-user-1",
        )
        db.add(demand)
        db.commit()
        db.refresh(demand)

        yield demand

        db.delete(demand)
        db.commit()

    finally:
        db.close()
