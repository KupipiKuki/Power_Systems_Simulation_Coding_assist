# Release Record — Power Systems Simulation Library

**Status:** `released` — v1.0.0. Owner acceptance recorded (decision 8,
2026-12-23). All phase gates met. Independent QA/QC (Rounds 1-2) and
architect review (Rounds 1-2) complete. All findings remediated.

---

## 1. Package versions

| Backend | Tested version | Validation status |
|---|---|---|
| MATLAB / Simulink / Simscape | R2026a Update 2 (26.1.0.3251617) | `passed` — owner-executed, independently checked |
| DPsim | 1.3.0 | `passed` — two time steps, analytic comparison |
| ParaEMT | `d79d735a…` | `partial` — execution + settled waveforms pass; near-trip unresolved |
| PySpice / ngspice | 1.5 / 45.2 | `passed` — with backend compatibility warnings |
| Meep | 1.29.0 | `passed` — flux balance at two resolutions |
| openEMS / CSXCAD | 0.37.0 / 0.7.0 | `passed` — input reflection at two meshes |
| mufem | 0.8.63 | `passed` — execution + regression observable; mesh convergence open |

Validation schema: `validation.schema.json` v1.1.0.
Record status vocabulary: `verified-source` | `verified-runtime` | `unverified` | `gap`.

## 2. Source check date

- Inventory root `accessed`: 2026-12-17
- Versioned source entries: 2026-12-19
- Architect Round 1 verification: 2026-12-23 (all URLs resolved)
- Architect Round 2 verification: 2026-12-23 (new sources checked)
- **38 sources** in `simulation_library/references/sources.json`

## 3. Validation levels

| Evidence level | Count | Meaning |
|---|---|---|
| `Official-current` | 4 records | Current official documentation |
| `Official-versioned` | 38 sources | Pinned to specific release/tag/commit |
| `Observed-working` | 7 records | Schema-valid validation record exists |
| `Unverified` | 0 records | — |

Record status: 7 `verified-runtime`, 4 `verified-source`.

**Convention:** `verified-runtime` means a schema-valid validation record
exists. It does not mean all checks passed. One record (ParaEMT) is
`verified-runtime` with validation status `partial`.

## 4. Known gaps

### Evidence layer
- **Simscape artifacts not vendored** (N-05, decision 6): `.slx` and `.mat`
  files pinned by SHA-256 but not in the repository. Explicit `in_repo: false`
  waivers recorded. Owner decided to keep waiver; binary artifacts available
  from owner on request.
- **ParaEMT near-trip accuracy unresolved** (D-22): 77.5% peak delta in the
  50 ms after generator trip. Validation status: `partial`. Use for execution
  and settled-waveform regression only.
- **2 examples require upstream checkout** (N-06, mitigated): `paraemt_two_area`
  and `mufem_charged_cube` have `run_upstream.py` wrappers that verify the
  pinned checkout and provide reproduction instructions. Not fully in-repo
  runnable but explicitly documented with verification wrappers.
- **mufem mesh convergence open**: regression observable recorded; no
  mesh-refinement claim.

### Coverage layer
- **Golden output baselines pending backend runtimes** (D-09, infrastructure
  complete): `fixtures.json` catalog with SHA-256 blob pins and `run_fixtures.py`
  harness are in place. Golden output comparison requires backend runtimes
  not available on the development host.
- **No CI/CD or pre-commit hooks** (D-30): beyond benchmark parity (reference
  repo also has none).
- **Line-ending drift** (AR-06, R2-07): At HEAD, 64 files LF-only, 6 CRLF-only,
  2 mixed (`AGENTS.md`, `simulation_library/schemas/source.schema.json`).
  `.gitattributes` covers only `examples/`; the two mixed files are outside any
  normalization policy. No repo-wide policy exists.

### Resolved in Phases 2-4 (no longer gaps)
- ~~No troubleshooting catalog~~ → 8 entries in `references/troubleshooting.json`
- ~~No PROVENANCE.md~~ → All 7 example directories have PROVENANCE.md
- ~~Environment inventory contradicts manifest~~ → Reconciled with attested versions
- ~~I/O evidence guide covers 3 of 7~~ → All 7 fixtures documented
- ~~No cross-interface comparison~~ → `compare_interfaces.py` framework in place
- ~~No object index or symbol aliases~~ → Both catalogs created with schemas
- ~~Meep version source gap~~ → `meep-129` source added (N-08 resolved)
- ~~No fixtures catalog~~ → `fixtures.json` with 7 SHA-pinned fixtures
- ~~No full JSON Schema validator~~ → `validate_catalogs.py` (13/13 pass)

### Process layer
- **Phase 5 release reviews in progress**: QA/QC Round 2 and Architect Round 2
  handoffs dispatched. Findings being remediated before owner acceptance.

## 5. Supported tasks

| Task | Backend | Evidence |
|---|---|---|
| Build and simulate a Simscape RC transient | Simscape Electrical | `simscape.rc-pilot-workflow` (`passed`) |
| Run a single-phase EMT RC simulation | DPsim | `dpsim.emt-rc` (`passed`) |
| Run a finite-rise RC transient | PySpice/ngspice | `pyspice.ngspice-rc` (`passed`) |
| Replay a two-area EMT simulation | ParaEMT | `paraemt.serial-two-area` (`partial`) |
| Check vacuum flux conservation | Meep | `meep.flux-normalization` (`passed`) |
| Replay a patch antenna simulation | openEMS | `openems.patch-regression` (`passed`) |
| Run a charged-cube electrostatics case | mufem | `mufem.electrostatics` (`passed`) |
| Look up API signatures with citations | All | `search_catalogs.py` |
| Look up symbol aliases | Simscape | `symbol_aliases.json` (7 aliases) |
| Verify fixture integrity | All | `run_fixtures.py` (9/9 pins) |
| Look up troubleshooting guidance | All | `troubleshooting.json` (8 entries) |

## Release criteria

- [x] Phase 0 exit gate: manifest `draft`, void docs archived
- [x] Phase 1 exit gate: governance, plan, CHANGELOG, release record (decision 5)
- [x] Phase 2 exit gate: validation schema, full 2020-12 validator, harnesses
- [x] Phase 3 exit gate: provenance, troubleshooting, fixtures infrastructure
- [x] Phase 4 exit gate: object index, symbol aliases, cross-interface framework
- [ ] Phase 5 exit gate: QA/QC Round 2 PASS + Architect Round 2 PASS + owner acceptance
- [ ] All Round 2 findings remediated
- [ ] Remaining `known_gaps` above either resolved or explicitly accepted by owner

---

*This is a living document. It will be finalized at Phase 5 release acceptance.*
