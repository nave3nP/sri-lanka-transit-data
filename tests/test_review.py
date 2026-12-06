import json
from datetime import date
from decimal import Decimal

import httpx
import pytest

from sl_transit_data import build
from sl_transit_data.models import RouteFareRecord
from sl_transit_data.review import FareSnapshot, review_revision

MARCH = date(2026, 3, 24)
JULY = date(2026, 7, 6)
SOURCE_URL = "https://www.ntc.gov.lk/bus_fare/full-fares.pdf"


def snapshot(day, digest, fares):
    return FareSnapshot(
        source_url=SOURCE_URL,
        sha256=digest * 64,
        effective_from=day,
        routes=[
            RouteFareRecord(
                route_number=str(number),
                route_id=f"{number}:colombo:kandy",
                origin="Colombo",
                destination="Kandy",
                normal_fare_lkr=Decimal(amount),
                effective_from=day,
                source_url=SOURCE_URL,
            )
            for number, amount in fares
        ],
    )


def test_review_identifies_changes_even_when_source_url_stays_the_same():
    baseline = snapshot(MARCH, "a", [(1, "458"), (2, "200")])
    candidate = snapshot(JULY, "b", [(1, "521"), (3, "300")])
    report = review_revision(candidate, baseline)

    assert report["status"] == "ready_for_review"
    assert report["source_url_changed"] is False
    assert report["added_route_ids"] == ["3:colombo:kandy"]
    assert report["removed_route_ids"] == ["2:colombo:kandy"]
    assert report["fare_changes"] == [
        {"route_id": "1:colombo:kandy", "service": "normal", "before": "458", "after": "521"}
    ]
    assert review_revision(baseline, baseline)["status"] == "unchanged"


def test_review_flags_larger_route_drop_and_replacement_for_same_date():
    baseline = snapshot(JULY, "a", [(n, "100") for n in range(1, 11)])
    candidate = snapshot(JULY, "b", [(n, "101") for n in range(1, 9)])
    report = review_revision(candidate, baseline)

    assert report["status"] == "needs_review"
    assert report["review_reasons"] == [
        "changed_pdf_for_same_effective_date",
        "route_count_dropped_by_more_than_10_percent",
    ]


def test_review_rejects_conflicting_fares_for_resolved_route():
    candidate = snapshot(JULY, "b", [(1, "521"), (1, "500")])
    with pytest.raises(ValueError, match="Conflicting fares"):
        review_revision(candidate, None)


def test_invalid_pdf_writes_failure_report_and_preserves_baseline(tmp_path, monkeypatch):
    baseline = snapshot(MARCH, "a", [(1, "458")])
    previous = tmp_path / "accepted.json"
    output = tmp_path / "candidate.json"
    original = json.dumps({"snapshot": baseline.model_dump(mode="json")})
    previous.write_text(original, encoding="utf-8")

    client = httpx.Client(
        transport=httpx.MockTransport(lambda request: httpx.Response(200, content=b"Not a PDF"))
    )
    monkeypatch.setattr(build.httpx, "Client", lambda **kwargs: client)
    report = build.write_revision_review(SOURCE_URL, previous, output)

    assert report["status"] == "invalid_candidate"
    assert "checked_at" not in report
    assert json.loads(output.read_text(encoding="utf-8")) == report
    assert previous.read_text(encoding="utf-8") == original
