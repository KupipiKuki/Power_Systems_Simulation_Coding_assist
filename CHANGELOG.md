# Changelog

All dates are backed by `git log`. Decision numbers refer to
`docs/implementation_plan.md` §11.

## Phase 0 — Triage (2026-12-22)

- Manifest `status` reclassified `released` → `draft` (`f3952e2`, decision 1).
  The prior release claim was not supportable: no independent QA/QC, no
  architect review, no changelog, no release record.
- `docs/handoff.md` deleted (`72a45a2`, decision 2). Contained informal
  chat-log prose rather than a structured handoff.
- Void documents archived to `archive/void_round1/` (`3ad2e81`, decision 2):
  old `implementation_plan.md`, root `SKILL.md`, `simulation_library/skill.md`.

## Phase 1 — Governance (2026-12-22 to 2026-12-23)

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
- CHANGELOG.md and release record created (`1140f0b`, D-06, D-07).
- Phase 1 exit accepted (`1140f0b`, decision 5).

## Phase 2 — Validation infrastructure (2026-12-22 to 2026-12-23)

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
  (`aa8cf00`, D-05). 13/13 files pass.
- `requirements-validation.txt` added (`aa8cf00`, D-17).
- `run_examples.py` harness added (`aa8cf00`, D-18).
- `examples/.gitattributes` added — SHA pin protection (`aa8cf00`, D-15, AR-06).
- `search_catalogs.py` rewritten with `--check` and `--stats` modes
  (`aa8cf00`, D-20, D-29).
- Phase 2 exit gate met: full 2020-12 validation passes, all validation
  records schema-valid, drift detectable, SHA pins protected.

## Phase 3 — Evidence hardening (2026-12-23)

- PROVENANCE.md added to all 7 example directories (`9d0a16e`, D-21).
- Environment inventory reconciled with manifest (`9d0a16e`, D-14, N-09).
- I/O evidence guide completed to 7/7 fixtures (`9d0a16e`, N-07).
- Meep version source gap resolved: `meep-129` added (`9d0a16e`, N-08).
- Entry point wrappers added for paraemt/mufem (`b9f93ef`, N-06).
- Troubleshooting catalog created: 8 entries + schema (`b9f93ef`, D-10).
- Fixtures catalog created: 7 fixtures with SHA-256 blob pins + schema
  (`5144480`, D-09).
- `run_fixtures.py` harness added (`5144480`, D-19). 9/9 pins pass.
- Owner decision 6: keep Simscape artifact waiver (`9d0a16e`).

## Phase 4 — Retrieval and indexing (2026-12-23)

- Object index created: 8 tools + schema (`e1c71ac`, D-12).
- Symbol alias registry created: 7 aliases + schema (`e1c71ac`, D-12).
- Cross-interface comparison tool created (`e1c71ac`, D-11).
- Workflows README index added (`e1c71ac`, D-28).
- LICENSE reference added in simulation_library/ (`e1c71ac`, D-25).
- Schema version consistency fixed: sources.json aligned to 0.1.0
  (`e1c71ac`, D-27).

## Phase 5 — Release reviews (2026-12-23)

- QA/QC Round 2 and Architect Round 2 handoffs dispatched (`c356b27`).
- QA/QC Round 2 report received (`22e2c3a`): PASS WITH FINDINGS — NOT READY.
  31/32 checks pass; 13 new findings (R2-01 through R2-13).
- Architect Round 2 report received (`3f9c986`): PASS WITH FINDINGS — NOT READY.
  9 new findings (AR2-01 through AR2-09).
- Round 2 findings remediated (`e58bda3`, `69701ab`): all R2-01…R2-13 and
  AR2-01…AR2-09 resolved.
- Correctness coding by GLM5.3-Flash (`ff02119`, `0b5dc18`): shared
  `repo_utils.py`, automated `test_enforcement.py` (8/8), unified
  `verify_all.py` (7/7 gates), `.pre-commit-config.yaml`.
- Follow-up fixes (`dfac385`): `.gitignore` for `__pycache__/`, docstring
  typo fix in `compare_interfaces.py`.
- R2-11 resolved (`783b906`, decision 7): Round 2 QA/QC model attribution
  corrected to DeepSeek V4.1 Flash (Mistral-hosted, via Mistral Vibe CLI).
  Three-role model satisfied — all four roles distinct.

## v1.0.0 — Release (2026-12-23)

- Owner acceptance recorded (decision 8). Manifest `status` reclassified
  `draft` → `released`.
- All verification gates pass: `verify_all.py` 7/7.
- Merged to `main`, tagged `v1.0.0`.
