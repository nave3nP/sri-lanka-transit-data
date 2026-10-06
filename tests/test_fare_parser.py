from datetime import date
from decimal import Decimal

from sl_transit_data.parsers.ntc_fares import parse_fare_table_row, _split_wide_table_row

SOURCE = "https://www.ntc.gov.lk/bus_fare/2026/July/Inter%20Provincial%20Full%20Bus%20Fare.pdf"


def test_parse_fare_table_row():
    result = parse_fare_table_row(
        ["1", "Colombo", "Kandy", "521.00", "--", "868.00"],
        source_url=SOURCE,
        effective_from=date(2026, 7, 6),
    )

    assert result is not None
    assert result.route_number == "1"
    assert result.origin == "Colombo"
    assert result.destination == "Kandy"
    assert result.normal_fare_lkr == Decimal("521.00")
    assert result.semi_luxury_fare_lkr is None
    assert result.luxury_fare_lkr == Decimal("868.00")
    assert result.effective_from == date(2026, 7, 6)


def test_header_row_is_ignored():
    result = parse_fare_table_row(
        ["Route No.", "Service", "", "Normal Service Fare", "Semi Luxury Fare", "AC Service Fare"],
        source_url=SOURCE,
        effective_from=None,
    )
    assert result is None


def test_two_up_pdf_row_is_split():
    row = [
        "1", "Colombo", "Kandy", "521.00", "--", "868.00",
        "64/98", "Panadura", "Ampara", "1368.00", "1710.00", "--",
    ]
    halves = _split_wide_table_row(row)
    assert halves == [row[:6], row[6:12]]
