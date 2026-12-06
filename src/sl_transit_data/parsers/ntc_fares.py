from __future__ import annotations

import re
from collections.abc import Iterable
from datetime import date
from decimal import Decimal, InvalidOperation
from io import BytesIO

import pymupdf  # PyMuPDF

from sl_transit_data.models import RouteFareRecord
from sl_transit_data.normalize import clean_route_number, clean_text
from sl_transit_data.places import resolve_place_id

_HEADER_WORDS = {"route no.", "route no", "service", "normal service fare", "semi luxury fare", "ac service fare"}
_ROUTE_RE = re.compile(r"^[0-9]+(?:[-/][0-9]+)*(?:\s+[0-9]+)?$")
_PDF_EFFECTIVE_DATE_RE = re.compile(
    r"^\s*(?P<notice>\d{4}\.\d{2}\.\d{2})\s+දින\b"
    r"|^\s*අන්තර්[^\n]*?(?P<title>\d{4}\.\d{2}\.\d{2})[ \t]*$",
    re.MULTILINE,
)


def _pdf_effective_date(header: str) -> date | None:
    for match in _PDF_EFFECTIVE_DATE_RE.finditer(header):
        value = match.group("notice") or match.group("title")
        try:
            return date.fromisoformat(value.replace(".", "-"))
        except ValueError:
            continue
    return None


def _fare(value: str | None) -> Decimal | None:
    if value is None:
        return None
    token = clean_text(value).replace(",", "")
    if token in {"", "--", "-", "n/a", "N/A"}:
        return None
    token = token.replace("Rs.", "").replace("Rs", "").strip()
    try:
        return Decimal(token)
    except InvalidOperation as exc:
        raise ValueError(f"invalid fare value: {value!r}") from exc


def _looks_like_header(row: list[str]) -> bool:
    cells = {clean_text(cell).lower() for cell in row if clean_text(cell)}
    return bool(cells & _HEADER_WORDS)


def _normalize_row(row: Iterable[object]) -> list[str]:
    return [clean_text("" if cell is None else str(cell)) for cell in row]


def parse_fare_table_row(
    row: list[str],
    *,
    source_url: str,
    effective_from: date | None,
) -> RouteFareRecord | None:
    """Parse one logical row from the NTC full route-wise fare table.

    Expected logical columns:
    route number, origin, destination, normal fare, semi-luxury fare, AC/luxury fare.
    Header and empty rows return ``None``.
    """
    row = _normalize_row(row)
    if not any(row) or _looks_like_header(row):
        return None
    if len(row) < 6:
        raise ValueError(f"expected at least 6 columns, got {len(row)}: {row!r}")

    route_number, origin, destination, normal, semi_luxury, luxury = row[:6]
    if not route_number or not _ROUTE_RE.match(route_number):
        return None
    if not origin or not destination:
        return None
    route_number = clean_route_number(route_number)
    origin_id = resolve_place_id(origin)
    destination_id = resolve_place_id(destination)
    route_id = f"{route_number}:{origin_id}:{destination_id}" if origin_id and destination_id else None

    return RouteFareRecord(
        route_number=route_number,
        origin=origin,
        destination=destination,
        origin_id=origin_id,
        destination_id=destination_id,
        route_id=route_id,
        normal_fare_lkr=_fare(normal),
        semi_luxury_fare_lkr=_fare(semi_luxury),
        luxury_fare_lkr=_fare(luxury),
        effective_from=effective_from,
        source_url=source_url,
    )


def _split_wide_table_row(row: list[str]) -> list[list[str]]:
    """Split the common two-up PDF layout into one or two logical 6-column rows."""
    row = _normalize_row(row)
    if len(row) >= 12:
        return [row[:6], row[6:12]]
    return [row]


def extract_route_fares_pdf(
    pdf_bytes: bytes,
    *,
    source_url: str,
    effective_from: date | None,
) -> list[RouteFareRecord]:
    """Extract route-level fares from an NTC full-fare PDF using PyMuPDF tables."""
    records: list[RouteFareRecord] = []
    document = pymupdf.open(stream=BytesIO(pdf_bytes), filetype="pdf")
    try:
        if effective_from is None and document.page_count:
            first_page = document[0]
            header_rect = pymupdf.Rect(0, 0, first_page.rect.width, 100)
            effective_from = _pdf_effective_date(first_page.get_text(clip=header_rect, sort=True))
        for page in document:
            tables = page.find_tables()
            for table in tables.tables:
                # Four-column super-luxury tables use a different fare schema.
                if table.col_count < 6:
                    continue
                for raw_row in table.extract():
                    for logical_row in _split_wide_table_row(raw_row):
                        record = parse_fare_table_row(
                            logical_row,
                            source_url=source_url,
                            effective_from=effective_from,
                        )
                        if record is not None:
                            records.append(record)
    finally:
        document.close()

    # Dedupe exact route/origin/destination triples while preserving source order.
    unique: dict[tuple[str, str, str], RouteFareRecord] = {}
    for record in records:
        key = (record.route_number, record.origin.casefold(), record.destination.casefold())
        if key in unique and unique[key].fares() != record.fares():
            raise ValueError(
                f"Conflicting fares for {record.route_number}: {record.origin} → {record.destination}"
            )
        unique[key] = record
    return list(unique.values())
