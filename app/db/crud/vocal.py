from typing import Optional
from sqlalchemy.orm import Session
from ..models.vocal import Vocal


def get_by_hash(db: Session, file_hash: str) ->Optional[vocal] :
    """
    interroge la table vocaux
    filtre sur la colonne hash_fichier
    retourne le premier résultat trouvé, ou None
    param : db une session, la colonne du filtre
    """
    return db.query(Vocal).filter(Vocal.file_hash == file_hash).first()  