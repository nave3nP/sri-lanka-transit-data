import json
from datetime import UTC, date, datetime

import pytest

from sl_transit_data.models import RouteFareRecord
from sl_transit_data.publish import publish_dataset, rollback_dataset
from sl_transit_data.review import FareSnapshot, review_revision

NOW = datetime(2026, 12, 6, 0, 0, tzinfo=UTC)


def write_review(path, effective_from, amount, fingerprint):
    url = f"https://www.ntc.gov.lk/bus_fare/{effective_from}/Full Bus Fare.pdf"
    snapshot = FareSnapshot(
        source_url=url,
        sha256=fingerprint * 64,
        effective_from=effective_from,
        routes=[
            RouteFareRecord(
                route_number="1",
                origin="Colombo",
                destination="Kandy",
                route_id="1:colombo:kandy",
                origin_id="colombo",
                destination_id="kandy",
                effective_from=effective_from,
                source_url=url,
                normal_fare_lkr=amount,
            )
        ],
    )
    report = review_revision(snapshot, None)
    report["checked_at"] = "2026-12-05T20:00:00+00:00"
    path.write_text(json.dumps(report), encoding="utf-8")


def test_publish_versions_and_restore_previous_version(tmp_path):
    march = tmp_path / "march.json"
    july = tmp_path / "july.json"
    store = tmp_path / "store"
    write_review(march, date(2026, 3, 24), "458", "a")
    write_review(july, date(2026, 7, 6), "521", "b")

    previous = publish_dataset([march], store, now=NOW)
    current = publish_dataset([march, july], store, now=NOW)
    assert previous != current
    pointer = json.loads((store / "current.json").read_text())
    assert pointer["version"] == current
    assert pointer["last_successful_source_check_at"] == "2026-12-05T20:00:00+00:00"
    dataset = json.loads((store / pointer["dataset"]).read_text())
    assert dataset["active_revision"] == "2026-07-06"
    assert len(dataset["routes"][0]["history"]) == 2

    rollback_dataset(store, previous)
    restored = json.loads((store / "current.json").read_text())
    assert restored["version"] == previous


def test_failed_review_and_corrupt_rollback_leave_pointer_intact(tmp_path):
    march = tmp_path / "march.json"
    write_review(march, date(2026, 3, 24), "458", "a")
    version = publish_dataset([march], tmp_path, now=NOW)
    pointer = tmp_path / "current.json"
    current = pointer.read_bytes()
    bad_review = tmp_path / "bad.json"
    bad_review.write_text('{"status":"invalid_candidate"}', encoding="utf-8")

    with pytest.raises(ValueError, match="successful review"):
        publish_dataset([bad_review], tmp_path, now=NOW)
    dataset = tmp_path / "versions" / version / "dataset.json"
    dataset.write_text("{}")
    with pytest.raises(ValueError, match="does not match"):
        rollback_dataset(tmp_path, version)
    assert pointer.read_bytes() == current
