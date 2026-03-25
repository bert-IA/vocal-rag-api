from sqlalchemy import Column, Text, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import uuid


class Base(DeclarativeBase):
    pass


class Vocal(Base):
    __tablename__ = "vocaux"

    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nom_fichier     = Column(Text, nullable=False, unique=True)
    url_distant     = Column(Text, nullable=False, unique=True)
    transcription   = Column(Text)
    duree_secondes  = Column(Integer)
    embedding       = Column(Vector(768))            
    theme_principal = Column(Text)
    sous_themes     = Column(ARRAY(Text))
    tranche_age     = Column(Text)                  
    niveau_langage  = Column(Text)                 
    date_ingestion  = Column(DateTime(timezone=True), server_default=func.now())
    hash_fichier    = Column(Text, unique=True)      
