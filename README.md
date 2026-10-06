# sri-lanka-transit-data

Open, developer-friendly Sri Lankan public transport data built from official sources.

> Status: **v0.1 starter** — source discovery + normalized route schema + privacy-safe sample dataset.

## Why this exists

Sri Lankan public transport information is published across web pages, PDFs, timetables, fare notices and statistical reports. This project turns those official sources into versioned, machine-readable data that can later be exported to CSV, JSON and GTFS.

The goal is **data infrastructure**, not another bus booking app.

## V0.1 scope

V0.1 focuses on **inter-provincial bus routes published by the National Transport Commission (NTC)**.

The project currently provides:

- official-source discovery from NTC pages
- a stable route snapshot schema
- normalization helpers
- CSV/JSON sample outputs
- provenance fields for every record
- tests
- a privacy rule that excludes permit-holder personal data

The first full snapshot will use route-level fields only:

- route number
- origin
- destination
- service class
- licensed/operating count when published as an aggregate
- source snapshot date
- source URL

## Verified official source families

- NTC inter-provincial timetable pages
- NTC bus-fare pages and route-wise fare publications
- NTC permit-summary publications
- NTC National Transport Statistics reports

Detailed route annexures in the latest statistics publication are labelled **"As at 2022"**, so this repository preserves that date instead of presenting them as 2026 data.

## Privacy boundary

Some official permit publications contain operator names, addresses and vehicle identifiers. This project intentionally does **not** republish those fields. See [DATA_POLICY.md](DATA_POLICY.md).

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'

sltransit discover
pytest
```

To print discovered official source links as JSON:

```bash
sltransit discover --json
```

## Data model

Example record:

```json
{
  "route_number": "1",
  "origin": "Colombo-11",
  "destination": "Kandy",
  "service_class": "normal",
  "vehicle_count": 91,
  "snapshot_date": "2022-12-31",
  "source_name": "National Transport Commission",
  "source_url": "https://www.ntc.gov.lk/corporate/pdf/2024/stat/Stat2024-EN.pdf"
}
```

`origin` and `destination` retain the official source spelling. Optional normalized fields can be added later without destroying source fidelity.

## Repository layout

```text
src/sl_transit_data/
  cli.py
  models.py
  normalize.py
  sources/ntc.py
  parsers/ntc_statistics.py

data/sample/
  routes.csv
  routes.json

tests/
docs/
```

## Roadmap

- **v0.1** — inter-provincial route schema, official-source discovery, historical NTC snapshot
- **v0.2** — current route/fare extraction from NTC publications
- **v0.3** — stops/fare stages and route-stop relationships
- **v0.4** — railway stations and train services
- **v0.5** — coordinates and route geometry
- **v1.0** — GTFS-compatible export

## Source attribution

This project is independent and is not affiliated with the National Transport Commission or Government of Sri Lanka. Source documents remain the property of their respective publishers. Each data record should retain enough provenance to trace it back to the official source.

## License

Code is released under the MIT License. Dataset licensing depends on the rights and terms applicable to each source; see [DATA_POLICY.md](DATA_POLICY.md) before redistributing derived datasets.
