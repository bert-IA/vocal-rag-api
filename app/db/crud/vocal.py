from typing import Optional
from sqlalchemy.orm import Session
from ..models.vocal import Vocal


def get_by_hash(db: Session, file_hash: str) -> Optional[Vocal]:
    """
    interroge la table vocaux, filtre sur la colonne file_hash
    retourne le premier résultat trouvé, ou None


    Args:
        db (Session):  session de comminication avec la base
        file_hash (str):  hash SHA-256 du fichier à rechercher.

    Returns:
        Optional[Vocal]: retourne une ligne de la table correpondant au hash si existant ou None
    """

    return db.query(Vocal).filter(Vocal.file_hash == file_hash).first()


def create(db: Session, vocal: Vocal) -> Vocal:
    db.add(vocal)
    db.commit()
    db.refresh(vocal)
    return vocal
