from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from io import BytesIO
import re
from typing import Iterable

import pymupdf  # PyMuPDF

from sl_transit_data.models import RouteFareRecord
from sl_transit_data.normalize import clean_route_number, clean_text

_HEADER_WORDS = {"route no.", "route no", "service", "normal service fare", "semi luxury fare", "ac service fare"}
_ROUTE_RE = re.compile(r"^[0-9]+(?:[-/][0-9]+)*(?:\s+[0-9]+)?$")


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

    return RouteFareRecord(
        route_number=clean_route_number(route_number),
        origin=clean_text(origin),
        destination=clean_text(destination),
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
        for page in document:
            tables = page.find_tables()
            for table in tables.tables:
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
        unique[key] = record
    return list(unique.values())
