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

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_name = Column(Text, nullable=False, unique=True)
    remote_url = Column(Text, nullable=False, unique=True)
    transcription = Column(Text)
    duration_seconds = Column(Integer)
    embedding = Column(Vector(3072))
    main_theme = Column(Text)
    sub_themes = Column(ARRAY(Text))
    age_group = Column(ARRAY(Text), nullable=True)
    audience = Column(Text)
    ingestion_date = Column(DateTime(timezone=True), server_default=func.now())
    file_hash = Column(Text, unique=True)
