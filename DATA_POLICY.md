# Data policy

## Principles

1. Prefer official government sources.
2. Preserve the source publication/snapshot date.
3. Never present historical data as current.
4. Keep source URLs and provenance with derived records.
5. Publish only fields needed for public-transport use.

## Personal data

Some NTC permit documents may contain operator names, residential/business addresses, phone numbers, vehicle registration identifiers or other person-linked information.

This repository does **not** publish those fields.

Permit-level material may only be used to derive non-personal route-level information such as:

- route number
- origin
- destination
- service class
- aggregate permit/service counts
- snapshot/publication date

Raw permit PDFs are not committed to this repository.

## Source files

Large or third-party source PDFs should normally be downloaded during processing and excluded from git. Store their URL, publication date and checksum instead.
