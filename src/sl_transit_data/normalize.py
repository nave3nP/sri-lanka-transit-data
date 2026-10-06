import re

from .models import ServiceClass


def clean_text(value: str) -> str:
    """Normalize whitespace without changing the source wording."""
    return re.sub(r"\s+", " ", value.strip())


def clean_route_number(value: str) -> str:
    value = clean_text(value)
    value = re.sub(r"\s*/\s*", "/", value)
    value = re.sub(r"\s*-\s*", "-", value)
    return value


def parse_service_class(value: str) -> ServiceClass:
    token = clean_text(value).lower().replace("-", " ")
    token = re.sub(r"\s+", " ", token)

    aliases = {
        "normal": ServiceClass.NORMAL,
        "semi luxury": ServiceClass.SEMI_LUXURY,
        "semiluxury": ServiceClass.SEMI_LUXURY,
        "luxury": ServiceClass.LUXURY,
        "super luxury": ServiceClass.SUPER_LUXURY,
        "superluxury": ServiceClass.SUPER_LUXURY,
        "expressway": ServiceClass.EXPRESSWAY,
    }
    return aliases.get(token, ServiceClass.UNKNOWN)
