from __future__ import annotations

import csv
from datetime import date
from decimal import Decimal
import json
from pathlib import Path

import httpx

from .models import RouteFareRecord
from .parsers.ntc_fares import extract_route_fares_pdf
from .places import PLACES
from .sources.ntc import discover_ntc_links, find_full_route_fare_source


def _json_value(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, date):
        return value.isoformat()
    if hasattr(value, "unicode_string"):
        return str(value)
    return value


def record_dict(record: RouteFareRecord) -> dict[str, object]:
    raw = record.model_dump()
    return {key: _json_value(value) for key, value in raw.items()}


def write_route_outputs(records: list[RouteFareRecord], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "routes.csv"
    json_path = output_dir / "routes.json"

    rows = [record_dict(record) for record in records]
    fieldnames = list(RouteFareRecord.model_fields)

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    places = [
        {"id": place.id, "name_si": place.name_si, "name_en": place.name_en}
        for place in PLACES
    ]
    (output_dir / "places.json").write_text(
        json.dumps(places, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    return csv_path, json_path


def build_current_routes(
    output_dir: Path = Path("data/current"),
    *,
    timeout: float = 30.0,
) -> tuple[list[RouteFareRecord], str, Path, Path]:
    links = discover_ntc_links(timeout=timeout)
    source = find_full_route_fare_source(links)
    effective_from = date.fromisoformat(source.effective_from) if source.effective_from else None

    headers = {"User-Agent": "sri-lanka-transit-data/0.2 (+public-data research)"}
    with httpx.Client(headers=headers, timeout=timeout, follow_redirects=True) as client:
        response = client.get(source.url)
        response.raise_for_status()
        pdf_bytes = response.content

    records = extract_route_fares_pdf(
        pdf_bytes,
        source_url=source.url,
        effective_from=effective_from,
    )
    if not records:
        raise RuntimeError("No route rows were extracted from the NTC full-fare PDF")

    csv_path, json_path = write_route_outputs(records, output_dir)
    return records, source.url, csv_path, json_path
