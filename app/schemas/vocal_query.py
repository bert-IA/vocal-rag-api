from pathlib import Path
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field, field_validator, model_validator
from enum import Enum


class Audience(str, Enum):
    enfant = "enfant"
    adulte = "adulte"


class VocalSearchRequest(BaseModel):
    question: str
    audience: Audience
    age_group: Optional[str] = None
    max_distance: float = Field(default=0.5, ge=0.0, le=1.0)
    limit: int = Field(default=2, ge=1, le=5)

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("La question ne peut pas être vide.")
        return value.strip()

    @field_validator("age_group")
    @classmethod
    def normalize_age_group(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @model_validator(mode="after")
    def validate_child_age_group(self):
        if self.audience == Audience.enfant and not self.age_group:
            raise ValueError("age_group est requis quand audience='enfant'.")
        return self


class VocalResult(BaseModel):
    id: UUID
    transcription: str
    file_path: Path
    main_theme: str
    sub_themes: list[str]
    audience: Audience
    distance: float


class VocalSearchResult(BaseModel):
    results: List[VocalResult]
    message: Optional[str] = None
    status: Optional[str] = None
