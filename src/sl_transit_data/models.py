from datetime import date
from decimal import Decimal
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
    """Historical route/service snapshot from NTC statistics publications."""

    route_number: str = Field(min_length=1)
    origin: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    service_class: ServiceClass
    vehicle_count: int | None = Field(default=None, ge=0)
    snapshot_date: date
    source_name: str = "National Transport Commission"
    source_url: AnyHttpUrl

class RouteFareRecord(BaseModel):
    """Route-level record extracted from an official NTC full-fare publication."""

    route_number: str = Field(min_length=1)
    origin: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    origin_id: str | None = None
    destination_id: str | None = None
    route_id: str | None = None
    normal_fare_lkr: Decimal | None = Field(default=None, ge=0)
    semi_luxury_fare_lkr: Decimal | None = Field(default=None, ge=0)
    luxury_fare_lkr: Decimal | None = Field(default=None, ge=0)
    effective_from: date | None = None
    source_name: str = "National Transport Commission"
    source_url: AnyHttpUrl

    def fares(self) -> dict[str, Decimal | None]:
        return {
            ServiceClass.NORMAL.value: self.normal_fare_lkr,
            ServiceClass.SEMI_LUXURY.value: self.semi_luxury_fare_lkr,
            ServiceClass.LUXURY.value: self.luxury_fare_lkr,
        }
