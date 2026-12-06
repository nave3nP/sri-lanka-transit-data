from __future__ import annotations

import csv
import json
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

import httpx

from .history import build_fare_history
from .models import RouteFareRecord
from .parsers.ntc_fares import extract_route_fares_pdf
from .places import PLACES
from .review import FareSnapshot, read_fare_snapshot, review_revision
from .sources.ntc import discover_ntc_links, find_full_route_fare_source

FARE_HTTP_HEADERS = {"User-Agent": "sri-lanka-transit-data/0.2 (+public-data research)"}


def _download_route_fares(
    client: httpx.Client, source_url: str, *, effective_from: date | None = None
) -> list[RouteFareRecord]:
    response = client.get(source_url)
    response.raise_for_status()
    records = extract_route_fares_pdf(
        response.content, source_url=source_url, effective_from=effective_from
    )
    if not records:
        raise RuntimeError(f"No route rows were extracted from {source_url}")
    return records


def write_fare_history(
    source_urls: list[str], output: Path, *, as_of: date, timeout: float = 30.0
) -> None:
    with httpx.Client(headers=FARE_HTTP_HEADERS, timeout=timeout, follow_redirects=True) as client:
        publications = [_download_route_fares(client, url) for url in dict.fromkeys(source_urls)]
    history = build_fare_history(publications, as_of=as_of)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_revision_review(
    source_url: str | None, baseline_path: Path | None, output: Path, *, timeout: float = 30.0
) -> dict[str, object]:
    baseline = None
    if baseline_path is not None:
        if baseline_path.resolve() == output.resolve():
            raise ValueError("Choose a review output path different from the baseline")
        accepted = json.loads(baseline_path.read_text(encoding="utf-8"))
        baseline = FareSnapshot.model_validate(accepted["snapshot"])

    try:
        effective_from = None
        if source_url is None:
            source = find_full_route_fare_source(discover_ntc_links(timeout=timeout))
            source_url = source.url
            if source.effective_from:
                effective_from = date.fromisoformat(source.effective_from)
        with httpx.Client(headers=FARE_HTTP_HEADERS, timeout=timeout, follow_redirects=True) as client:
            response = client.get(source_url)
            response.raise_for_status()
        candidate = read_fare_snapshot(
            response.content, source_url, effective_from=effective_from
        )
        report = review_revision(candidate, baseline)
        report["checked_at"] = datetime.now(UTC).isoformat()
    except (httpx.HTTPError, LookupError, RuntimeError, ValueError) as exc:
        report = {
            "status": "invalid_candidate",
            "source_url": source_url,
            "baseline_sha256": baseline.sha256 if baseline else None,
            "error": str(exc),
        }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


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

    with httpx.Client(headers=FARE_HTTP_HEADERS, timeout=timeout, follow_redirects=True) as client:
        records = _download_route_fares(client, source.url, effective_from=effective_from)

    csv_path, json_path = write_route_outputs(records, output_dir)
    return records, source.url, csv_path, json_path
