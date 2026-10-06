# Route snapshot schema

| Field | Type | Required | Description |
|---|---|---:|---|
| `route_number` | string | yes | Route identifier exactly as published |
| `origin` | string | yes | Source spelling of origin |
| `destination` | string | yes | Source spelling of destination |
| `service_class` | enum | yes | normal, semi_luxury, luxury, super_luxury, expressway, unknown |
| `vehicle_count` | integer/null | no | Aggregate count when officially published |
| `snapshot_date` | date | yes | Date the source says the data applies to |
| `source_name` | string | yes | Publishing authority |
| `source_url` | URL | yes | Original official source |

A future schema version may add normalized place identifiers, stop sequences, coordinates, fares, schedule/calendar information and GTFS mappings.
