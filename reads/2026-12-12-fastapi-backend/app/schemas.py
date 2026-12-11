from datetime import date
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

Source = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Takeaway = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]
Minutes = Annotated[int, Field(ge=1, le=600)]


class EntryCreate(BaseModel):
    source: Source
    takeaway: Takeaway
    minutes: Minutes = 30
    read_on: date = Field(default_factory=date.today)


class EntryUpdate(BaseModel):
    source: Source | None = None
    takeaway: Takeaway | None = None
    minutes: Minutes | None = None
    read_on: date | None = None

    @field_validator("*", mode="before")
    @classmethod
    def reject_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("field can be omitted, but not null")
        return value


class EntryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    takeaway: str
    minutes: int
    read_on: date


class Stats(BaseModel):
    sessions: int
    total_minutes: int
    current_streak: int
