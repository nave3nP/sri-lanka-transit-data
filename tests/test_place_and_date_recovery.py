from datetime import date

import pytest

from sl_transit_data.parsers.ntc_fares import _pdf_effective_date, parse_fare_table_row
from sl_transit_data.places import resolve_place_id


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("2026.07.06 දින 0001 පැයේ සිට (2026.07.05 මධ්‍යම රාත්‍රියෙන් පසු)", date(2026, 7, 6)),
        ("අන්තර් පළාත් බස් සේවා සම්පූර්ණ ප්‍රවේශපත්‍ර ගාස්තු 2026.03.24", date(2026, 3, 24)),
        ("2026.07.32 දින 0001 පැයේ සිට", None),
        ("Report printed 2026.07.03", None),
    ],
)
def test_date_from_official_pdf_heading(title, expected):
    assert _pdf_effective_date(title) == expected


@pytest.mark.parametrize(
    ("origin", "destination", "expected"),
    [
        ("ඛකොළඹ", "මහනලු ර", "1:colombo:kandy"),
        ("ඛකාළඹ", "මහනවු ර", "1:colombo:kandy"),
        ("මහනුවර", "Colombo", "1:kandy:colombo"),
        ("Colombo", "Unverified town", None),
    ],
)
def test_route_ids_stabilize_source_variants_without_guessing(origin, destination, expected):
    row = parse_fare_table_row(
        ["1", origin, destination, "521.00", "--", "1018.00"],
        source_url="https://www.ntc.gov.lk/bus_fare/full-fares.pdf",
        effective_from=None,
    )
    assert row is not None
    assert row.origin == origin
    assert row.destination == destination
    assert row.route_id == expected


def test_town_names_resolve_in_both_languages():
    assert resolve_place_id("මහනුවර") == resolve_place_id("Kandy") == "kandy"
