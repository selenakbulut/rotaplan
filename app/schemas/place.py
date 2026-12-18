from datetime import date, datetime, time
from typing import Self
import datetime as dt

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PlaceCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=200)
    address: str | None = Field(default=None, max_length=300)
    notes: str | None = Field(default=None, max_length=1000)
    visit_date: date | None = None
    visit_time: time | None = None

    @model_validator(mode="after")
    def check_time_requires_date(self) -> Self:
        if self.visit_time is not None and self.visit_date is None:
            raise ValueError("Ziyaret saati için ziyaret tarihi de girilmelidir.")
        return self

class PlaceUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=200)
    address: str | None = Field(default=None, max_length=300)
    notes: str | None = Field(default=None, max_length=1000)
    visit_date: date | None = None
    visit_time: time | None = None

    @field_validator("name")
    @classmethod
    def reject_null(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("Bu alan null olamaz.")
        return value

class PlaceResponse(BaseModel):
    id: int
    trip_id: int
    name: str
    address: str | None
    notes: str | None
    notes: str | None
    visit_date: date | None
    visit_time: time | None
    created_at: datetime
    updated_at: datetime

class ItineraryDay(BaseModel):
    date: dt.date
    day_number: int
    places: list[PlaceResponse]

class ItineraryResponse(BaseModel):
    trip_id: int
    days: list[ItineraryDay]
    unscheduled: list[PlaceResponse]