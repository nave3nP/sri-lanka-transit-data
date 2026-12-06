# Implementation plan

## Data

- **DATA-01** Verify parser output, dates and sample fares against March and July NTC PDFs.
- **DATA-02** Depends on DATA-01. Map verified names to stable town and directional route IDs.
- **DATA-03** Depends on DATA-02. Join compatible revisions and preserve future and unavailable fare states.
- **DATA-04** Depends on DATA-03. Compare PDF fingerprints and fares and report suspect revisions.
- **DATA-05** Depends on DATA-04. Publish reviewed JSON versions, keep a rollback target and check sources daily.

## Web

- **WEB-01** Depends on DATA-05 and the approved direction. Scaffold Next.js and validate sample and configured published stores.
- **WEB-02** Depends on WEB-01. Build Sinhala and English town suggestions, swapping and input validation.
- **WEB-03** Depends on WEB-02. Match directed routes and keep searches shareable and reloadable.
- **WEB-04** Depends on WEB-03. Filter and compare prices within one service class.
- **WEB-05** Depends on WEB-03 and WEB-04. Verify loading, no-match, filtered-empty and failure states.
- **ROUTE-01** Depends on WEB-03. Add shareable details, current fare and provenance.
- **ROUTE-02** Depends on ROUTE-01 and DATA-03. Display dated revisions and future fares.
- **RELEASE-01** Depends on DATA-05, WEB-05 and ROUTE-02. Verify and release the approved public demo.

## Mobile

- **MOBILE-01** Depends on RELEASE-01. Reuse the dataset for search and route details.
- **MOBILE-02** Depends on MOBILE-01. Save and remove journeys and reopen them in airplane mode after cold start.
- **MOBILE-03** Depends on MOBILE-02. Validate updates and keep the previous snapshot on download failure.
- **RELEASE-02** Depends on MOBILE-03. Verify both platform test builds and create the portfolio walkthrough.
