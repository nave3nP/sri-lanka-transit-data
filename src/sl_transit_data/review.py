from datetime import date
from decimal import Decimal
from hashlib import sha256

from pydantic import BaseModel, Field

from .models import RouteFareRecord
from .parsers.ntc_fares import extract_route_fares_pdf


class FareSnapshot(BaseModel):
    source_url: str
    sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    effective_from: date
    routes: list[RouteFareRecord] = Field(min_length=1)


def read_fare_snapshot(
    pdf_bytes: bytes, source_url: str, *, effective_from: date | None = None
) -> FareSnapshot:
    records = extract_route_fares_pdf(
        pdf_bytes, source_url=source_url, effective_from=effective_from
    )
    dates = {record.effective_from for record in records}
    if len(dates) != 1 or None in dates:
        raise ValueError("The PDF did not yield routes with one verified effective date")
    return FareSnapshot(
        source_url=source_url,
        sha256=sha256(pdf_bytes).hexdigest(),
        effective_from=next(iter(dates)),
        routes=records,
    )


def _index_routes(snapshot: FareSnapshot) -> dict[str, RouteFareRecord]:
    indexed = {}
    for route in snapshot.routes:
        if route.route_id is None:
            continue
        previous = indexed.get(route.route_id)
        if previous is not None and previous.fares() != route.fares():
            raise ValueError(f"Conflicting fares for resolved route {route.route_id}")
        indexed[route.route_id] = route
    return indexed


def _amount(value: Decimal | None) -> str | None:
    return str(value) if value is not None else None


def review_revision(candidate: FareSnapshot, baseline: FareSnapshot | None) -> dict[str, object]:
    source_url = candidate.source_url
    source_url_changed = baseline is not None and baseline.source_url != source_url
    unchanged = baseline is not None and baseline.sha256 == candidate.sha256
    if unchanged:
        candidate = baseline

    before = _index_routes(baseline) if baseline else {}
    after = _index_routes(candidate)
    before_unresolved = (
        {route.route_number for route in baseline.routes if route.route_id is None}
        if baseline else set()
    )
    after_unresolved = {route.route_number for route in candidate.routes if route.route_id is None}

    changes = []
    for route_id in sorted(before.keys() & after.keys()):
        old_fares = before[route_id].fares()
        for service, new in after[route_id].fares().items():
            old = old_fares[service]
            if old != new:
                changes.append({
                    "route_id": route_id,
                    "service": service,
                    "before": _amount(old),
                    "after": _amount(new),
                })

    added = after.keys() - before.keys()
    removed = before.keys() - after.keys()
    uncertain_added = {key for key in added if after[key].route_number in before_unresolved}
    uncertain_removed = {key for key in removed if before[key].route_number in after_unresolved}

    reasons = []
    if baseline and not unchanged:
        if candidate.effective_from < baseline.effective_from:
            reasons.append("candidate_predates_baseline")
        elif candidate.effective_from == baseline.effective_from:
            reasons.append("changed_pdf_for_same_effective_date")
        if len(candidate.routes) * 10 < len(baseline.routes) * 9:
            reasons.append("route_count_dropped_by_more_than_10_percent")
    if not after and not unchanged:
        reasons.append("no_resolved_routes")

    return {
        "status": "unchanged" if unchanged else "needs_review" if reasons else "ready_for_review",
        "review_reasons": reasons,
        "baseline_sha256": baseline.sha256 if baseline else None,
        "source_url": source_url,
        "source_url_changed": source_url_changed,
        "route_counts": {
            "baseline": len(baseline.routes) if baseline else None,
            "candidate": len(candidate.routes),
            "resolved_candidate": len(after),
        },
        "added_route_ids": sorted(added - uncertain_added),
        "removed_route_ids": sorted(removed - uncertain_removed),
        "unresolved_comparison_route_ids": sorted(uncertain_added | uncertain_removed),
        "fare_changes": changes,
        "snapshot": candidate.model_dump(mode="json"),
    }
