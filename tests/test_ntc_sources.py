from sl_transit_data.sources.ntc import SourceLink, _is_actionable, find_full_route_fare_source


def test_actionable_filter_keeps_transit_sources_and_drops_navigation():
    assert _is_actionable("https://www.ntc.gov.lk/Bus_info/time_table.php")
    assert _is_actionable(
        "https://www.ntc.gov.lk/bus_fare/2026/July/Inter%20Provincial%20Full%20Bus%20Fare.pdf"
    )
    assert not _is_actionable("https://www.ntc.gov.lk/Passenger_guide/passenger_rights.php")


def test_find_full_route_fare_source_prefers_dated_candidate():
    links = [
        SourceLink(
            page="fares",
            label="Full Bus Fare",
            url="https://www.ntc.gov.lk/bus_fare/2025/Full Bus Fare.pdf",
            kind="fare_pdf",
            effective_from="2025-07-04",
        ),
        SourceLink(
            page="fares",
            label="Full Bus Fare",
            url="https://www.ntc.gov.lk/bus_fare/2026/July/Inter Provincial Full Bus Fare.pdf",
            kind="fare_pdf",
            effective_from="2026-07-06",
        ),
    ]
    selected = find_full_route_fare_source(links)
    assert selected.effective_from == "2026-07-06"
