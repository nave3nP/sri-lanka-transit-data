# sri-lanka-transit-data

An unofficial, community-maintained open-data project for Sri Lankan public transport, built from official sources.

> Status: **v0.2** — NTC source discovery + current inter-provincial route/fare extraction.

## Why this exists

Sri Lankan public transport information is published across web pages, PDFs, timetables, fare notices and statistical reports. This project turns those official sources into versioned, machine-readable data that can later be exported to CSV, JSON and GTFS.

The goal is **data infrastructure**, not another bus booking app.

## Current scope

The current build focuses on **inter-provincial bus routes published by the National Transport Commission (NTC)**.

The extractor dynamically discovers the NTC's currently linked **route-wise full bus fare PDF** and derives route-level records from it. This gives us a current official source for:

- route number
- origin
- destination
- normal fare, when published
- semi-luxury fare, when published
- luxury/AC fare, when published
- effective date, when it can be read from the source page
- source URL

The project does **not** hard-code one revision date. When the NTC replaces the current fare publication, discovery should select the newly linked document.

## Current dataset

The current dataset contains **433 routes** generated from the **2026 NTC inter-provincial fare publication**. Source URLs are included in the generated records and should be used to revalidate the data against the official NTC sources, since publications and route data may change.

## Privacy boundary

Some NTC permit publications contain operator names, addresses, bus registration numbers and other person/vehicle-level details. This project intentionally does **not** republish those fields. See [DATA_POLICY.md](DATA_POLICY.md).

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
```

### Discover official NTC resources

```bash
sltransit discover
```

Use `--all` only for diagnostics if you want the general NTC navigation links too:

```bash
sltransit discover --all
```

JSON output:

```bash
sltransit discover --json
```

### Build the route dataset

```bash
sltransit build-routes
```

This writes:

```text
data/current/routes.csv
data/current/routes.json
```

Then inspect the generated dataset:

```bash
sltransit stats
```

## Web fare explorer

From the repository root, use Node.js 20.9 or newer and run:

```bash
cd web
npm ci
npm run dev
```

Open `http://localhost:3000` to search by Sinhala or English town names,
compare fares by service class and open a route's revision history. For
example, search from Kataragama to Jaffna for two routes to compare.

The bundled sample contains six towns and 15 verified routes from the March
and July 2026 NTC tables. Set `FARE_DATA_DIR` to the absolute path of a
published store containing `current.json` and `versions/` to load a different
snapshot. See the [published dataset contract](docs/schema.md#published-web-and-mobile-contract).

Run `npm run typecheck`, `npm run lint` and `npm run build` from `web/`.

## Route record

Example shape:

```json
{
  "route_number": "1",
  "origin": "Colombo",
  "destination": "Kandy",
  "normal_fare_lkr": "521.00",
  "semi_luxury_fare_lkr": null,
  "luxury_fare_lkr": "868.00",
  "effective_from": "2026-07-06",
  "source_name": "National Transport Commission",
  "source_url": "https://www.ntc.gov.lk/.../Inter%20Provincial%20Full%20Bus%20Fare.pdf"
}
```

Values above illustrate the schema; generated output is always taken from the current official publication discovered at runtime.

## Repository layout

```text
src/sl_transit_data/
  build.py
  cli.py
  models.py
  normalize.py
  sources/ntc.py
  parsers/ntc_fares.py
  parsers/ntc_statistics.py

data/sample/
data/current/             # generated locally; not required to exist before first build

tests/
docs/
```

## Data quality rules

- preserve official route number and place spellings
- keep source provenance on every record
- do not infer missing fares
- do not treat an old statistics annexure as current data
- deduplicate only exact route/origin/destination triples
- fail the build when no route rows can be extracted

## Roadmap

- **v0.1** — project foundation and historical route schema
- **v0.2** — current route/fare extraction from NTC publications
- **v0.3** — fare stages, stops and route-stop relationships
- **v0.4** — railway stations and train services
- **v0.5** — coordinates and route geometry
- **v1.0** — GTFS-compatible export

## Source attribution

This is an unofficial community/open-data project. It is independent and is not affiliated with the National Transport Commission or Government of Sri Lanka. Source documents remain the property of their respective publishers. Each generated record retains provenance back to its official source.

## License

Code is released under the MIT License. Dataset licensing depends on the rights and terms applicable to each source; see [DATA_POLICY.md](DATA_POLICY.md) before redistributing derived datasets.
