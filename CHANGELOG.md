# Changelog

All dates are backed by `git log`. Decision numbers refer to
`docs/implementation_plan.md` §11.

## Phase 0 — Triage (2026-12-20)

- Manifest `status` reclassified `released` → `draft` (`f3952e2`, decision 1).
  The prior release claim was not supportable: no independent QA/QC, no
  architect review, no changelog, no release record.
- `docs/handoff.md` deleted (`72a45a2`, decision 2). Contained informal
  chat-log prose rather than a structured handoff.
- Void documents archived to `archive/void_round1/` (`3ad2e81`, decision 2):
  old `implementation_plan.md`, root `SKILL.md`, `simulation_library/skill.md`.

## Phase 1 — Governance (2026-12-20 to 2026-12-23)

- New `docs/implementation_plan.md` with phase gates, owner decision log,
  evidence levels, three-role governance (`3ad2e81`).
- New root `SKILL.md` (router) and `simulation_library/skill.md`
  (authoritative) (`3ad2e81`).
- Expanded `README.md` project map (`3ad2e81`).
- QA/QC Round 1 commissioned and completed (`fcc9eb5`, `283fdc2`, `accb8d1`).
  Verdict: FAIL on release claim, PASS WITH FINDINGS on handoff.
  30 register defects + 9 new findings.
- Handoff register corrected per QA/QC §8.1 (`2ea1545`).
- QA/QC template fixed: model identity placeholder + attestation marker
  (`2ea1545`, N-01).
- Architect/auditor role assigned to Qwen3.8-Flash (`d0f9c9d`, decision 3).
- Architect Round 1 completed (`d703436`). Verdict: PASS WITH FINDINGS.
  Technical evidence layer verified. 12 findings (AR-01 through AR-12).
- Phase 1 exit accepted (`decision 5`).

## Phase 2 — Validation infrastructure (2026-12-20 to 2026-12-23)

- `validation.schema.json` created with closed status vocabulary
  (`236092b`, N-04, decision 4).
- All 7 `validation.json` records reclassified to schema v1.1.0
  (`236092b`, `e342b0c`). Prior valid data preserved; labels normalized.
- ParaEMT reclassified `passed-with-scope-limit` → `partial` (`236092b`, D-22).
- `record.schema.json` extended with `verified-runtime` status (`236092b`, D-13).
- 7 records reclassified `verified-source` → `verified-runtime` (`236092b`).
- `check_package.py` extended to enforce validation schema (`236092b`, `e342b0c`).
- Architect corrections AR-01 through AR-05, AR-07 applied (`e342b0c`):
  skill.md staleness fixed, `review_date` required (schema v1.1.0),
  source pointers corrected, mufem pinned source added.
- `validate_catalogs.py` added — full JSON Schema Draft 2020-12 validator
  (`aa8cf00`, D-05). 9/9 files pass.
- `requirements-validation.txt` added (`aa8cf00`, D-17).
- `run_examples.py` harness added (`aa8cf00`, D-18).
- `examples/.gitattributes` added — SHA pin protection (`aa8cf00`, D-15, AR-06).
- `search_catalogs.py` rewritten with `--check` and `--stats` modes
  (`aa8cf00`, D-20, D-29).
- Phase 2 exit gate met: full 2020-12 validation passes, all validation
  records schema-valid, drift detectable, SHA pins protected.
