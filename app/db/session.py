from sqlalchemy import create_engine  # fonction pour créer le moteur
from sqlalchemy.orm import sessionmaker  # fonction pour créer une fabrique de sessions

from ..core.config import settings  # l'objet qu'on vient de créer


engine = create_engine(settings.database_url)  # crée le moteur avec l'URL de la base

SessionLocal = sessionmaker(  # crée la fabrique de sessions
    autocommit=False,  # False : on commit manuellement
    autoflush=False,  # False : on contrôle les flush
    bind=engine,  # on lie au moteur créé au-dessus
)


def get_db():
    db = SessionLocal()
    try:
        yield db  # ← donne la session à FastAPI
    finally:
        db.close()  # ← toujours fermée, même si une exception survient
