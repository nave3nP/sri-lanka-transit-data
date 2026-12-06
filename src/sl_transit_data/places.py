from dataclasses import dataclass
from unicodedata import normalize

from .normalize import clean_text


@dataclass(frozen=True)
class Place:
    id: str
    name_si: str
    name_en: str
    source_names: tuple[str, ...] = ()


PLACES = (
    Place("colombo", "කොළඹ", "Colombo", ("ඛකොළඹ", "ඛකාළඹ")),
    Place("kandy", "මහනුවර", "Kandy", ("මහනලු ර", "මහනවු ර")),
    Place("kegalle", "කෑගල්ල", "Kegalle", ("කෑගල඼්", "කෑගලල්")),
    Place("negombo", "මීගමුව", "Negombo", ("මීගමුල", "මගී මවු")),
    Place("kataragama", "කතරගම", "Kataragama"),
    Place("jaffna", "යාපනය", "Jaffna", ("යාඳනය",)),
)


def _name_key(name: str) -> str:
    return normalize("NFC", clean_text(name)).casefold()


def resolve_place_id(source_name: str) -> str | None:
    key = _name_key(source_name)
    matches = [
        place.id
        for place in PLACES
        if any(key == _name_key(name) for name in (place.name_si, place.name_en, *place.source_names))
    ]
    return matches[0] if len(matches) == 1 else None
