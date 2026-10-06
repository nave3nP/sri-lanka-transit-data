from datetime import date
from enum import StrEnum

from pydantic import AnyHttpUrl, BaseModel, Field


class ServiceClass(StrEnum):
    NORMAL = "normal"
    SEMI_LUXURY = "semi_luxury"
    LUXURY = "luxury"
    SUPER_LUXURY = "super_luxury"
    EXPRESSWAY = "expressway"
    UNKNOWN = "unknown"


class RouteSnapshot(BaseModel):
    route_number: str = Field(min_length=1)
    origin: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    service_class: ServiceClass
    vehicle_count: int | None = Field(default=None, ge=0)
    snapshot_date: date
    source_name: str = "National Transport Commission"
    source_url: AnyHttpUrl
