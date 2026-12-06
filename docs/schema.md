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

## Fare revision history

`sltransit build-history PDF_URL [PDF_URL ...]` reads whole editions of the same
official full-route fare table. Use `--as-of YYYY-MM-DD` to select a reference date.
The default is the current date in Sri Lanka.

The JSON contains `as_of`, `active_revision`, `revisions` and `routes`. Each
revision records its effective date, source URL and unresolved route count.
Matched directional routes contain separate `current`, `history` and `upcoming`
entries. Each entry retains its effective date and source URL, with service-class
fares as decimal rupee strings or null. The active revision is the latest
effective table on or before the reference date. A fare missing from that table
stays unavailable, with earlier values retained in history.

## Revision review reports

`sltransit review-revision [PDF_URL] --baseline accepted.json -o candidate.json`
compares a candidate with an accepted full-fare snapshot. Omit the URL to
discover the current NTC file and omit the baseline for a first review.

The report records a content fingerprint, source and successful check time,
counts, resolved route changes and uncertain route comparisons. An identical PDF
is `unchanged`. A reissue for the same effective date, a candidate older than
the baseline or a route count drop of more than 10 percent needs special review.
Invalid PDFs produce an error report and a nonzero CLI exit without replacing
the accepted file.

## Published web and mobile contract

`sltransit publish-dataset ACCEPTED_REVIEW [ACCEPTED_REVIEW ...]` writes a
content-addressed version under `data/published/versions/` and then updates
`current.json`. Set `--store` to publish to a different directory. Pass review
reports only after accepting them. Use `sltransit rollback-dataset VERSION`
with the same store to restore an archived version.

The pointer contains `version` (the dataset SHA-256), `dataset` (its
store-relative path) and `last_successful_source_check_at` (UTC offset-bearing
timestamp from the latest included revision's successful check). The dataset
contains `schema_version` (currently 1), the verified bilingual `places` list
and the fare history fields above. Its current fares are computed on `as_of`.
Refresh the publication when a future revision becomes effective.

The daily NTC workflow creates a review artifact. Set the
`FARE_REVIEW_BASELINE_URL` repository variable to an accessible accepted
review report to compare against it. Acceptance and publication are separate
steps.

## Future extensions

Planned additions include stable normalized place IDs, stop sequences, coordinates, route geometry, schedule/calendar information and GTFS mappings.
