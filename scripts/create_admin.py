from app.db.session import SessionLocal
from app.db.models.user import User
from app.db.crud.user import get_user_by_email
from app.core.security import hash_password
import logging


logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

db = SessionLocal()
try:
    email = input("entrer votre email : ")
    password = input("entrer votre mot de passe : ")
    if not get_user_by_email(db, email):
        user = User(email=email, hashed_password=hash_password(password))
        db.add(user)
        db.commit()
        logger.info("Admin créé avec succès")
    else:
        logger.error("cet email à déjà un compte")
finally:
    db.close()
