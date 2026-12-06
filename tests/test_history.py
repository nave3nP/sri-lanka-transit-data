from datetime import date

import pytest

from sl_transit_data.history import build_fare_history
from sl_transit_data.parsers.ntc_fares import parse_fare_table_row

MARCH = date(2026, 3, 24)
JULY = date(2026, 7, 6)


def fare(day, *, route="1", destination="Kandy", normal="458.00", luxury="--"):
    record = parse_fare_table_row(
        [route, "Colombo", destination, normal, "--", luxury],
        source_url=f"https://www.ntc.gov.lk/{day}.pdf",
        effective_from=day,
    )
    assert record is not None
    return record


def test_future_and_missing_fares_are_not_used_as_current():
    march = [fare(MARCH, luxury="830.00"), fare(MARCH, route="1-1", destination="Kegalle")]
    july = [fare(JULY, normal="521.00")]
    before = build_fare_history([july, march], as_of=date(2026, 7, 5))
    first = next(route for route in before["routes"] if route["route_id"] == "1:colombo:kandy")
    assert first["current"]["fares"]["normal"] == "458.00"
    assert first["upcoming"][0]["fares"]["normal"] == "521.00"

    after = build_fare_history([march, july], as_of=JULY)
    routes = {route["route_id"]: route for route in after["routes"]}
    first = routes["1:colombo:kandy"]
    assert first["current"]["fares"] == {"normal": "521.00", "semi_luxury": None, "luxury": None}
    assert [item["effective_from"] for item in first["history"]] == ["2026-07-06", "2026-03-24"]
    missing = routes["1-1:colombo:kegalle"]
    assert missing["current_status"] == "not_listed"
    assert missing["current"] is None
    assert missing["history"][0]["fares"]["normal"] == "458.00"


def test_unresolved_route_is_distinguished_from_missing_route():
    history = build_fare_history(
        [[fare(MARCH)], [fare(JULY, destination="Unverified town")]], as_of=JULY
    )
    assert history["routes"][0]["current_status"] == "unresolved"
    assert history["routes"][0]["current"] is None
    assert history["revisions"][-1]["unresolved_route_count"] == 1


def test_same_date_publications_require_review():
    with pytest.raises(ValueError, match="Multiple publications"):
        build_fare_history([[fare(JULY)], [fare(JULY, normal="521.00")]], as_of=JULY)
