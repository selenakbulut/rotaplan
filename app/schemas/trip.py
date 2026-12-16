from datetime import date, datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class TripCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=100)
    destination: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.end_date < self.start_date:
            raise ValueError("Bitiş tarihi başlangıç tarihinden önce olamaz.")
        return self

class TripUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=100)
    destination: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    start_date: date | None = None
    end_date: date | None = None

    @field_validator("title", "destination", "start_date", "end_date")
    @classmethod
    def reject_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("Bu alan null olamaz.")
        return value

class TripResponse(BaseModel):
    id: int
    owner_id: int
    title: str
    destination: str
    description: str | None
    start_date: date
    end_date: date
    created_at: datetime
    updated_at: datetime