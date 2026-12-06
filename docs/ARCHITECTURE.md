# Architecture

Use the existing Python importer for raw official PDF data. Verified town IDs make a directional route identity possible across official revisions. Candidate PDFs are fingerprinted and reviewed before acceptance.

The proposed published store exposes a small current pointer and immutable JSON versions. Next.js reads and validates that format. React Native uses the same files and stores saved journeys and the last valid snapshot locally. No database, login or separate application API is required for this read-only MVP. Use the [dataset contract](schema.md) and verify future-revision activation on the chosen host.
