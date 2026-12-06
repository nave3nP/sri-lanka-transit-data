from collections import defaultdict
from datetime import date

from .models import RouteFareRecord


def build_fare_history(
    publications: list[list[RouteFareRecord]], *, as_of: date
) -> dict[str, object]:
    """Build dated full-route history without carrying forward absent fares."""
    revisions = {}
    unresolved_by_date = {}
    routes = defaultdict(dict)
    for records in publications:
        dates = {record.effective_from for record in records}
        sources = {str(record.source_url) for record in records}
        if len(dates) != 1 or None in dates or len(sources) != 1:
            raise ValueError("Each publication must have one verified effective date and source")
        day = next(iter(dates))
        if day in revisions:
            raise ValueError(f"Multiple publications for {day}; review the sources")

        unresolved = [record for record in records if record.route_id is None]
        revisions[day] = {
            "effective_from": day.isoformat(),
            "source_url": next(iter(sources)),
            "unresolved_route_count": len(unresolved),
        }
        unresolved_by_date[day] = {record.route_number for record in unresolved}
        for record in records:
            if record.route_id is None:
                continue
            entries = routes[record.route_id]
            if day in entries:
                raise ValueError(f"Duplicate route {record.route_id} in {day} publication")
            entries[day] = record

    active_date = max((day for day in revisions if day <= as_of), default=None)
    active_unresolved = unresolved_by_date.get(active_date, set())
    output_routes = []
    for route_id, entries in sorted(routes.items()):
        history = []
        upcoming = []
        current = None
        route = entries[max(entries)]
        for day, record in sorted(entries.items()):
            entry = {
                "effective_from": day.isoformat(),
                "source_url": str(record.source_url),
                "fares": {
                    name: str(amount) if amount is not None else None
                    for name, amount in record.fares().items()
                },
            }
            if day <= as_of:
                history.append(entry)
            else:
                upcoming.append(entry)
            if day == active_date:
                current = entry

        if current is not None:
            status = "listed"
        elif active_date is None:
            status = "no_active_revision"
        elif route.route_number in active_unresolved:
            status = "unresolved"
        else:
            status = "not_listed"
        output_routes.append({
            "route_id": route_id,
            "route_number": route.route_number,
            "origin_id": route.origin_id,
            "destination_id": route.destination_id,
            "current_status": status,
            "current": current,
            "history": history[::-1],
            "upcoming": upcoming,
        })

    return {
        "as_of": as_of.isoformat(),
        "active_revision": active_date.isoformat() if active_date else None,
        "revisions": [revisions[day] for day in sorted(revisions)],
        "routes": output_routes,
    }
