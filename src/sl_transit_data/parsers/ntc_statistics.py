from datetime import date

from sl_transit_data.models import RouteSnapshot, ServiceClass
from sl_transit_data.normalize import clean_route_number, clean_text


def parse_annexure_row(
    row: list[str],
    *,
    service_class: ServiceClass,
    snapshot_date: date,
    source_url: str,
) -> RouteSnapshot:
    """Parse one NTC statistics-annexure row.

    Expected columns: serial number, route number, origin, destination, vehicle count.
    PDF/table extraction is intentionally kept separate from this pure parser so it
    can be tested deterministically.
    """
    if len(row) != 5:
        raise ValueError(f"expected 5 columns, got {len(row)}")

    _, route_number, origin, destination, vehicle_count = row

    return RouteSnapshot(
        route_number=clean_route_number(route_number),
        origin=clean_text(origin),
        destination=clean_text(destination),
        service_class=service_class,
        vehicle_count=int(vehicle_count.replace(",", "").strip()),
        snapshot_date=snapshot_date,
        source_url=source_url,
    )
