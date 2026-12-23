# Package checker schema coverage

`tools/check_package.py` reads three schemas: `source.schema.json`, `record.schema.json`, and `validation.schema.json`. It enforces the repository's supported schema subset: object closure (`additionalProperties: false`), required fields, scalar/array/object/null types, nonempty strings where specified, enumerations, regex IDs, minimum array sizes, ISO dates, HTTP(S) source URLs, unique IDs, source reference integrity, and the `Observed-working` validation-run requirement. It also checks the top-level source inventory required fields and manifest target map.

## Validation record enforcement (added Phase 2, per N-04)

The checker now validates every `validation.json` referenced by a record's `validation_run` against `validation.schema.json`:

- **Closed status vocabulary:** `passed` | `partial` | `failed` | `not-run`. Old free-text values (`run-successful`, `fixture-passed`, `passed-with-scope-limit`) are rejected.
- **`partial` and `failed` require `status_reason`** — a non-empty explanation of what passed and what did not.
- **`Observed-working` requires an `environment` object** — interpreter, platform, backend version.
- **Artifact integrity:** artifacts marked `in_repo: true` must exist on disk. Artifacts marked `in_repo: false` require a `waiver_reason`.
- **`schema_version` must be `"1.1.0"`** on every validation record.
- **`review_date` is required** on every validation record (ISO date, added in schema 1.1.0 per AR-02). Records missing a date fail the check.

## Record status vocabulary (updated Phase 2, per D-13)

`record.schema.json` `status` enum is now: `verified-source` | `verified-runtime` | `unverified` | `gap`.

- `verified-source`: Source-reviewed only. No runtime claim.
- `verified-runtime`: Requires `evidence: "Observed-working"` AND a schema-valid `validation_run`. The checker enforces both.
- `unverified`: Not verified.
- `gap`: Known gap.

The checker does not claim full JSON Schema 2020-12 conformance and has no third-party validator dependency. Schema keywords not explicitly implemented by the checker must not be added without extending and testing the checker. Negative tests confirm the checker rejects out-of-enum status values, missing required fields, and missing conditional requirements (status_reason, environment, waiver_reason).
