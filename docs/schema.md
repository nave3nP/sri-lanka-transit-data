# Current route/fare schema

| Field | Type | Required | Description |
|---|---|---:|---|
| `route_number` | string | yes | Route identifier as published by NTC |
| `origin` | string | yes | Official source spelling of origin |
| `destination` | string | yes | Official source spelling of destination |
| `origin_id`, `destination_id` | string/null | no | Verified town IDs |
| `route_id` | string/null | no | Stable route number and ordered town IDs when both endpoints resolve |
| `normal_fare_lkr` | decimal/null | no | Full-route normal-service fare |
| `semi_luxury_fare_lkr` | decimal/null | no | Full-route semi-luxury fare |
| `luxury_fare_lkr` | decimal/null | no | Full-route luxury/AC fare |
| `effective_from` | date/null | no | Effective date detected from the official source page or PDF |
| `source_name` | string | yes | Publishing authority |
| `source_url` | URL | yes | Official NTC publication used for extraction |

## Historical schema

`RouteSnapshot` remains available for dated NTC statistics annexures. Historical records use a `snapshot_date`, service class and optional aggregate vehicle count and are intentionally kept separate from the current fare-derived route records.

## Future extensions

Planned additions include stable normalized place IDs, stop sequences, coordinates, route geometry, schedule/calendar information and GTFS mappings.
