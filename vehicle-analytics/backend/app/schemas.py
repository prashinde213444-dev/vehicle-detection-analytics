from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class VehicleEventCreate(BaseModel):
    source_id: str = Field(min_length=1, max_length=100)
    pipeline_session_id: str = Field(min_length=1, max_length=100)
    track_id: int = Field(ge=0)
    line_id: str = Field(min_length=1, max_length=100)
    vehicle_type: str = Field(min_length=1, max_length=50)
    vehicle_color: str = Field(default="unknown", min_length=1, max_length=50)
    direction: Literal["in", "out"]
    confidence: float = Field(ge=0, le=1)
    color_confidence: float | None = Field(default=None, ge=0, le=1)
    crossed_at: datetime

    @field_validator("crossed_at")
    @classmethod
    def require_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("crossed_at must include a timezone")
        return value


class VehicleEvent(VehicleEventCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class EventInsertResult(BaseModel):
    inserted: bool
    event: VehicleEvent | None = None
