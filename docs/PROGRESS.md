# Development handoff

## Recovery checkpoint

The earlier local worktree was removed by workspace maintenance. This branch restores the project decisions and task sequence from the conversation. Previous checks describe the lost worktree and must be rerun as each implementation slice is restored.

The previous local work included DATA-01 through DATA-05 and WEB-01. It was not on GitHub. The sample preview shows Colombo to Kandy, route 1. The checked March and July tables each yielded 433 rows. Six verified towns resolved 15 routes. The earlier Python suite passed 27 tests and the earlier web build passed local checks.

## Restored implementation

DATA-01 and the verified-catalogue slice of DATA-02 are restored on this branch. Both official PDFs yielded 433 rows with the expected effective dates. Fifteen routes in each edition resolved to verified town IDs. Colombo–Kandy fares matched the official tables, and importer export produced the bilingual catalogue. The restored suite passed 18 tests.

DATA-03 is restored. The `build-history` CLI combines official revisions by stable route ID and separates current, past and upcoming fares. Unlisted or unresolved routes retain history without carrying their old price forward. The CLI matched 15 routes across the official March and July PDFs. Colombo–Kandy changed from 458.00 to 521.00 LKR for normal service and from 830.00 to 1018.00 LKR for luxury service. The suite passed 21 tests, and Ruff and the Git diff check both passed.

DATA-04 is restored. The `review-revision` CLI detected 29 changes across 15 resolved routes when comparing the official March and July PDFs. A second review of the July PDF returned `unchanged`. A malformed candidate produced an error report and preserved the baseline in the regression test. The suite passed 25 tests, and Ruff and the Git diff check passed.

DATA-05 is restored. The CLI published the official March review, published March plus July as the active dataset, and restored the exact March manifest with rollback. The July dataset exposed six verified towns and 15 resolved routes. The suite passed 27 tests, Ruff passed, and the daily review workflow's shell syntax was checked. A scheduled run on GitHub is pending the default-branch release.

## Next implementation work

Restore and verify WEB-01 on the feature branch, then begin WEB-02. Public demo hosting and mobile distribution remain release decisions.
