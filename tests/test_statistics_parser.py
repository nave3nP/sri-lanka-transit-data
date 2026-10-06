from datetime import date

from sl_transit_data.models import ServiceClass
from sl_transit_data.parsers.ntc_statistics import parse_annexure_row


def test_parse_annexure_row():
    result = parse_annexure_row(
        ["2", "1", "Colombo-11", "Kandy", "91"],
        service_class=ServiceClass.NORMAL,
        snapshot_date=date(2022, 12, 31),
        source_url="https://www.ntc.gov.lk/corporate/pdf/2024/stat/Stat2024-EN.pdf",
    )

    assert result.route_number == "1"
    assert result.origin == "Colombo-11"
    assert result.destination == "Kandy"
    assert result.vehicle_count == 91
