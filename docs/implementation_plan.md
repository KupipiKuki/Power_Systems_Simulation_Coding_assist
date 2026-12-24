# Implementation Plan — Power Systems Simulation Coding Assistant

**Plan version:** 1.0
**Plan date:** 2026-12-20
**Status:** Active — supersedes all prior plans (see `archive/void_round1/`)
**Manifest state:** `released` (v1.0.0, decision 8 — owner acceptance 2026-12-23)

---

## 1. Where the project stands

This repository provides evidence-led coding assistance for electrical system
simulation across seven backends. Independent QA/QC Round 1
(`docs/handoffs/QA_QC_Round1_Report.md`) returned **FAIL** on the prior
`"released"` claim and identified 30 defects (20 confirmed, 9 misdescribed,
1 refuted) plus 9 new findings. The manifest was reclassified to `draft`
(decision 1) and the void documents were archived (decision 2).

| Area | State | Evidence |
|---|---|---|
| Manifest status | `released` (v1.0.0, decision 8) | `simulation_library/manifest.json:3` |
| Source inventory | 38 sources, citation metadata complete | `simulation_library/references/sources.json` |
| Catalog records | 11 records: 7 `verified-runtime`, 4 `verified-source` | `simulation_library/catalogs/records.json` |
| Example fixtures | 7 backends, 1 fixture each | `simulation_library/examples/` |
| Validation records | 7 `validation.json` files, governed by `validation.schema.json` v1.1.0 | `simulation_library/examples/*/validation.json` |
| Schema validation | Subset checker + full Draft 2020-12 validator (13/13 pass) | `simulation_library/tools/check_package.py`, `validate_catalogs.py` |
| Independent QA/QC | Rounds 1 and 2 complete | `docs/handoffs/QA_QC_Round1_Report.md`, `QA_QC_Round2_Report.md` |
| Architect review | Rounds 1 and 2 complete | `docs/audits/round1_architect_audit.md`, `round2_architect_audit.md` |
| Fixtures catalog | 7 fixtures with SHA-256 blob pins | `simulation_library/references/fixtures.json` |
| Troubleshooting catalog | 8 entries with schema | `simulation_library/references/troubleshooting.json` |
| CHANGELOG | Present with git-backed dates | `CHANGELOG.md` |
| Release record | Present with 5 named sections | `docs/release/README.md` |
| Object index | 8 tool entries with schema | `simulation_library/references/object_index.json` |
| Symbol aliases | 7 aliases with schema | `simulation_library/references/symbol_aliases.json` |

## 2. Evidence levels

| Label | Meaning | Requirement |
|---|---|---|
| `Official-current` | Backed by current official documentation | URL + access date + section |
| `Official-versioned` | Tied to a pinned release, tag, or commit | Version/tag + access date |
| `Observed-working` | Reproduced in a recorded target environment | Committed example + harness run + environment block + date |
| `Observed-export` | Value captured from an actual export or runtime inspection | Export artifact + environment |
| `Example-only` | Inspected but not executed | Source review only |
| `Inferred` | Provisional interpretation | Must be upgraded or removed |
| `Unverified` | Open question | Excluded from generated code |

**Rule:** `Observed-working` requires a reproducible run recorded in a
schema-validated `validation.json`. Catalog presence is not runtime validation.

## 3. Roles and governance

| Role | Responsibility | Current assignee |
|---|---|---|
| **Owner** | Decides which findings block merge; approves scope changes; accepts phases | Jason Cheers |
| **Architect/Auditor** | Independent technical review of catalogs, citations, runtime claims | Qwen3.8-Flash (assigned decision 3) |
| **Coder** | Implements packages per issued handoffs | Mistral Vibe |
| **Independent QA/QC** | Adversarial verification of packages against handoff checklists | DeepSeek V4.1 Flash (Rounds 1 and 2 complete; Round 2 via Mistral Vibe CLI, decision 7) |

**Rule:** No package is accepted without independent QA/QC and architect review.
The owner dispositions all findings before merge.

## 4. Phase map

| Phase | Objective | State | Exit gate |
|---|---|---|---|
| 0 — Triage | Stop false claims, establish honest baseline | **Complete** (decisions 1-2) | Manifest `draft`, void docs archived |
| 1 — Governance | Establish roles, phase gates, owner decision log | **Complete** (decision 5) | This plan + CHANGELOG + release record skeleton |
| 2 — Validation infrastructure | Full JSON Schema, harnesses, validation schema | **Complete** (11 of 11 items) | jsonschema validator passes, all validation.json schema-valid |
| 3 — Evidence hardening | Golden fixtures, provenance, troubleshooting | **Complete** (infrastructure); golden output baselines pending backend runtimes | SHA-256 pinned fixtures, PROVENANCE.md per example |
| 4 — Retrieval and indexing | Object index, symbol aliases, cross-interface | **Complete** (6 of 6 items) | Object index covers all backends, retrieval answers class-level queries |
| 5 — Release | Independent review, owner acceptance, tag | **Complete** — owner acceptance (decision 8), merged to `main`, tagged `v1.0.0` | QA/QC PASS + architect PASS + owner acceptance |

## 5. Phase 0 — Triage (complete)

| # | Action | Defect | Decision | Commit |
|---|---|---|---|---|
| 0.1 | Manifest `status`: `released` → `draft` | D-03 | 1 | `f3952e2` |
| 0.2 | Delete `docs/handoff.md` | D-04 | 2 | `72a45a2` |
| 0.3 | Archive void documents | D-08, D-16 | 2 | TBD |

## 6. Phase 1 — Governance (complete)

| # | Action | Defect | Deliverable | State |
|---|---|---|---|---|
| 1.1 | Replace void implementation plan | D-08 | This document | Done |
| 1.2 | Replace void skill files | D-16 | Root `SKILL.md` + `simulation_library/skill.md` | Done |
| 1.3 | Create CHANGELOG.md | D-06 | `CHANGELOG.md` with git-backed dates | **Done** |
| 1.4 | Create release record skeleton | D-07 | `docs/release/README.md` with 5 named sections | **Done** |
| 1.5 | Correct handoff register per QA/QC §8.1 | N-02, N-03, 9 misdescribed | Updated `QA_QC_Round1_Handoff.md` | **Done** (`2ea1545`) |
| 1.6 | Fix README.md project map | D-24 | Updated `README.md` | **Done** (`3ad2e81`) |
| 1.7 | Commission architect review | D-02 | `docs/audits/round1_architect_audit.md` | **Done** (`d703436`, decision 3) |

**Exit gate:** CHANGELOG exists with git-backed dates. Release record skeleton
exists. Architect review commissioned. All Priority 1-3 items from QA/QC
Round 1 dispositioned.

## 7. Phase 2 — Validation infrastructure (complete)

| # | Action | Defect | Deliverable | State |
|---|---|---|---|---|
| 2.1 | Add `validation.schema.json` with closed `status` enum | N-04 (Critical) | `simulation_library/schemas/validation.schema.json` | **Done** |
| 2.2 | Add `validate_catalogs.py` with full JSON Schema 2020-12 | D-05, D-29 | `simulation_library/tools/validate_catalogs.py` | **Done** |
| 2.3 | Add `requirements-validation.txt` | D-17 | `simulation_library/tools/requirements-validation.txt` | **Done** |
| 2.4 | Add `run_examples.py` harness | D-18 | `simulation_library/tools/run_examples.py` | **Done** |
| 2.5 | Add `.gitattributes` for example/fixture directories | D-15, AR-06 | `simulation_library/examples/.gitattributes` | **Done** |
| 2.6 | Add `--check` and `--stats` modes to `search_catalogs.py` | D-20, D-29 | Updated `simulation_library/tools/search_catalogs.py` | **Done** |
| 2.7 | Fix records.json evidence/status separation | D-13 | Schema change + data reclassification | **Done** |
| 2.8 | Validate all 7 `validation.json` against new schema | N-04 | All records pass or are reclassified | **Done** |
| 2.9 | Reclassify ParaEMT from `passed-with-scope-limit` to `partial` | D-22 | Updated `paraemt_two_area/validation.json` | **Done** |
| 2.10 | Extend `check_package.py` to enforce validation schema | N-04 | Updated `simulation_library/tools/check_package.py` | **Done** |
| 2.11 | Apply architect Round 1 corrections (AR-01 through AR-05, AR-07) | AR-01–AR-07 | Updated skill.md, schemas, sources.json, records.json | **Done** |

**Exit gate:** Full JSON Schema Draft 2020-12 validation passes (13/13 files).
All `validation.json` files are schema-valid (v1.1.0). Version drift is
detectable via `--check`. SHA-pinned files protected by `.gitattributes`.

**Verification:** `check_package.py` PASS (38 sources, 11 records).
`validate_catalogs.py` PASS (13/13 full 2020-12). `search_catalogs.py --check`
PASS. `run_fixtures.py` PASS (9/9 pins, 7/7 records). `run_examples.py`
correctly reports 7 skipped (no backends installed). Negative tests confirm
all enforcement paths catch injected defects.

## 8. Phase 3 — Evidence hardening (complete)

| # | Action | Defect | Deliverable | State |
|---|---|---|---|---|
| 3.1 | Keep Simscape `.slx`/`.mat` artifact waiver | N-05 (High) | Decision 6 recorded | **Done** |
| 3.2 | Add entry point wrappers for paraemt_two_area and mufem_charged_cube | N-06 | `run_upstream.py` in both directories | **Done** |
| 3.3 | Add PROVENANCE.md to each example directory | D-21 | 7 × `PROVENANCE.md` | **Done** |
| 3.4 | Complete fixture table in simulation_io_evidence.md to 7 of 7 | N-07 | Updated `docs/workflows/simulation_io_evidence.md` | **Done** |
| 3.5 | Resolve Meep version inconsistency | N-08 | `meep-129` source added; `backend_validation.md` fixed | **Done** |
| 3.6 | Create fixtures catalog with SHA-256 pins | D-09 | `simulation_library/references/fixtures.json` + schema | **Done** |
| 3.7 | Add `run_fixtures.py` harness | D-19 | `simulation_library/tools/run_fixtures.py` | **Done** |
| 3.8 | Create troubleshooting catalog | D-10 | `troubleshooting.json` (8 entries) + schema | **Done** |
| 3.9 | Fix environment_inventory.json contradictions | D-14, N-09 | Reconciled with attested versions | **Done** |

**Exit gate:** Fixtures pinned with SHA-256 (9/9 pass). Provenance recorded
for all 7 examples. Troubleshooting catalog populated (8 entries).
Environment inventory consistent with manifest. Golden output baselines
pending backend runtimes (infrastructure in place).

## 9. Phase 4 — Retrieval and indexing (complete)

| # | Action | Defect | Deliverable | State |
|---|---|---|---|---|
| 4.1 | Create thin object index | D-12 | `object_index.json` (8 tools) + schema | **Done** |
| 4.2 | Create symbol alias registry | D-12 | `symbol_aliases.json` (7 aliases) + schema | **Done** |
| 4.3 | Add cross-interface comparison tool | D-11 | `compare_interfaces.py` | **Done** |
| 4.4 | Add `docs/workflows/README.md` index | D-28 | `docs/workflows/README.md` | **Done** |
| 4.5 | Add LICENSE reference in simulation_library/ | D-25 | `simulation_library/LICENSE.md` | **Done** |
| 4.6 | Fix schema_version consistency | D-27 | `sources.json` aligned to `0.1.0` | **Done** |

**Exit gate:** Object index covers all 8 tools. Symbol aliases registry
prevents silent alias loss. Cross-interface comparison framework operational.
All 13 data files pass full Draft 2020-12 validation.

## 10. Phase 5 — Release (in progress)

| # | Action | Defect | Deliverable | State |
|---|---|---|---|---|
| 5.1 | Independent QA/QC Round 2 | D-01 | `docs/handoffs/QA_QC_Round2_Report.md` | **Complete** — all findings remediated (`e58bda3`, `69701ab`) |
| 5.2 | Architect review Round 2 | D-02 | `docs/audits/round2_architect_audit.md` | **Complete** — all findings remediated (`e58bda3`, `69701ab`) |
| 5.3 | Remediate Round 2 findings | R2-01…R2-13, AR2-01…AR2-09 | Various files | **Done** (`e58bda3`, `69701ab`) |
| 5.3a | Correctness coding (tool hardening) | R2-05 class, E1-E3 automation, D-30 | `repo_utils.py`, `test_enforcement.py`, `verify_all.py`, `.pre-commit-config.yaml` | **Done** (`ff02119`, `0b5dc18`, GLM5.3-Flash) |
| 5.4 | Complete owner decision log | D-08 | Section 11 below | **Done** (8 decisions) |
| 5.5 | Merge to `main`, delete phase branch | — | Clean git history | **Done** — owner acceptance (decision 8) |
| 5.6 | Tag release v1.0.0 | — | Git tag on acceptance commit | **Done** — owner acceptance (decision 8) |
| 5.7 | Add CI/CD or pre-commit hooks | D-30 | `.pre-commit-config.yaml` | **Done** (`0b5dc18`, GLM5.3-Flash) |

**Exit gate:** Independent QA/QC PASS. Architect review PASS. Owner acceptance
recorded as a numbered decision. Release tagged.

## 11. Owner decisions

| # | Date | Decision | Rationale |
|---|---|---|---|
| 1 | 2026-12-20 | Reclassify manifest `status` from `released` to `draft` | QA/QC Round 1 returned FAIL on release claim. The claim was not supportable: no independent QA/QC, no architect review, no changelog, no release record. |
| 2 | 2026-12-20 | Delete `docs/handoff.md`; declare `implementation_plan.md`, root `SKILL.md`, and `simulation_library/skill.md` void; archive all four | Old plan was flawed (26 lines, no phases/gates/decisions). Skill files did not meet standards. `docs/handoff.md` contained informal chat-log prose. All replaced rather than patched. |
| 3 | 2026-12-20 | Assign Qwen3.8-Flash as architect/auditor | D-02 remediation. Independent technical review of catalogs, citations, and runtime claims. Distinct from QA/QC role (DeepSeek, Round 1 complete). |
| 4 | 2026-12-20 | Approve evidence vocabulary for `validation.schema.json` status enum: `passed` / `partial` / `failed` / `not-run`. Prior valid work preserved — only status labels and schema compliance changed, no re-runs. | N-04 remediation. Owner confirmed prior validation data is valid; only structural/labeling fixes needed. |
| 5 | 2026-12-23 | Accept Phase 1 exit gate. CHANGELOG and release record to be completed as final Phase 1 deliverables. | Owner accepted Phase 1 exit. Governance foundation established: three roles named, phase gates documented, two independent reviews completed (QA/QC + architect). |
| 6 | 2026-12-23 | Keep Simscape artifact waiver (N-05). Do not vendor .slx/.mat binaries. SHA-256 pins + explicit waiver_reason is the final disposition. | Owner decision on Phase 3.1. Architect confirmed Observed-working is defensible under disclosure. Binary artifacts available from owner on request; SHA-256 pins allow verification. |
| 7 | 2026-12-23 | Confirm Round 2 QA/QC was performed by **DeepSeek V4.1 Flash** (Mistral-hosted) via the Mistral Vibe CLI. The CLI transport is orthogonal to model identity. Resolves R2-11: the three-role model is satisfied — Owner (Jason Cheers), Architect (Qwen3.8-Flash), Coder (Mistral Vibe), QA/QC (DeepSeek V4.1 Flash), all distinct models. | R2-11 governance finding. The Round 2 report's reviewer line self-identified as "Mistral Vibe (agent)" — the CLI, not the model. Owner corrected the attribution. No same-agent conflict exists. |
| 8 | 2026-12-23 | **Accept release v1.0.0.** Merge to `main`, tag `v1.0.0`. Manifest `status` reclassified `draft` → `released`. Skill will be tested in the NCM development pipeline. | All Phase 0-5 exit gates met. QA/QC Rounds 1-2 and architect Rounds 1-2 complete; all findings remediated. Correctness coding delivered by GLM5.3-Flash. All 7 verification gates pass via `verify_all.py`. |

## 12. Plan change log

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-20 | Initial governed plan. Supersedes void plan (archived at `archive/void_round1/implementation_plan.void.md`). Incorporates all QA/QC Round 1 findings (30 register defects + 9 new findings). Establishes phase gates, owner decision log, evidence levels, and three-role governance model. |
| 1.1 | 2026-12-23 | Round 2 remediation complete (R2-01…R2-13, AR2-01…AR2-09). Correctness coding delivered by GLM5.3-Flash (repo_utils, test_enforcement, verify_all, pre-commit). Decision 7 recorded: Round 2 QA/QC model attribution corrected to DeepSeek V4.1 Flash, resolving R2-11. Phase 5 states updated. |
| 1.2 | 2026-12-23 | **v1.0.0 released.** Decision 8: owner acceptance. Manifest `status` `draft` → `released`. Merged to `main`, tagged `v1.0.0`. All Phase 0-5 exit gates met. |

## 13. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Backend runtimes unavailable | Cannot re-attest Observed-working claims or generate golden output baselines | Record as attested-from-prior-run; infrastructure in place for when runtimes become available |
| Scope creep across 7 backends | Quality dilution | Phase gates limit work in progress; owner approves scope changes |
| Single-agent dependency | Same agent codes and reviews own work | Three-role model enforced; Round 2 reviews by independent agents |
| Documentation drift | Plans and release records become stale as work progresses | Round 2 reviews caught stale docs (R2-01, R2-02); updated in same commit as data changes going forward |
| Enforcement gaps in checkers | New catalog types not covered by referential integrity checks | AR2-04: extended check_package.py to cover symbol_aliases and object_index |
