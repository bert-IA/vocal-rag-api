from sqlalchemy import Column, Text, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.sql import func
from ..base_class import Base
import uuid
import enum


class DemandStatus(str, enum.Enum):
    pending = "pending"
    processed = "processed"
    rejected = "rejected"


class Demand(Base):
    __tablename__ = "demands"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    original_question = Column(Text, nullable=False)
    audience = Column(Text)
    age_group = Column(Text, nullable=True)
    user_need = Column(Text)
    main_theme = Column(Text)
    keywords = Column(ARRAY(Text))
    reformulation = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    user_id = Column(Text, nullable=True)
    status = Column(Text, nullable=False, default=DemandStatus.pending)
    notified = Column(Boolean, nullable=False, server_default="false")
