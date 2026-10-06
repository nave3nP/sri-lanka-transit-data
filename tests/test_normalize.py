from sl_transit_data.models import ServiceClass
from sl_transit_data.normalize import clean_route_number, clean_text, parse_service_class


def test_clean_text():
    assert clean_text("  Colombo   11 ") == "Colombo 11"


def test_clean_route_number():
    assert clean_route_number("122 / 210 - 2") == "122/210-2"


def test_service_aliases():
    assert parse_service_class("Semi Luxury") is ServiceClass.SEMI_LUXURY
    assert parse_service_class("SUPER-LUXURY") is ServiceClass.SUPER_LUXURY
