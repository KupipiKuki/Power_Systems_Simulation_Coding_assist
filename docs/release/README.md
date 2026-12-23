# Release Record — Power Systems Simulation Library

**Status:** `draft` — not yet released. This document defines the release
criteria and current state. A version tag will be applied only after all
phase gates are met and the owner accepts the release.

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
- Architect verification pass: 2026-12-23 (all 37 URLs resolved)
- 37 sources in `simulation_library/references/sources.json`

## 3. Validation levels

| Evidence level | Count | Meaning |
|---|---|---|
| `Official-current` | 4 records | Current official documentation |
| `Official-versioned` | 37 sources | Pinned to specific release/tag/commit |
| `Observed-working` | 7 records | Schema-valid validation record exists |
| `Unverified` | 0 records | — |

Record status: 7 `verified-runtime`, 4 `verified-source`.

**Convention:** `verified-runtime` means a schema-valid validation record
exists. It does not mean all checks passed. One record (ParaEMT) is
`verified-runtime` with validation status `partial`.

## 4. Known gaps

### Evidence layer
- **Simscape artifacts not vendored** (N-05): `.slx` and `.mat` files pinned
  by SHA-256 but not in the repository. Explicit `in_repo: false` waivers
  recorded. Phase 3.1 will vendor or re-scope.
- **2 examples lack in-repo entry points** (N-06): `paraemt_two_area` and
  `mufem_charged_cube` require upstream checkout.
- **ParaEMT near-trip accuracy unresolved** (D-22): 77.5% peak delta in the
  50 ms after generator trip. Validation status: `partial`.
- **Meep version source gap** (N-08): validated at 1.29.0 but no
  version-matched inventory source; `backend_validation.md` references 1.36.

### Coverage layer
- **No golden fixtures** (D-09): no regression baseline. Phase 3.6.
- **No troubleshooting catalog** (D-10): known failure modes undocumented.
  Phase 3.8.
- **No PROVENANCE.md** in example directories (D-21). Phase 3.3.
- **Environment inventory contradicts manifest** (D-14): 6 of 7 backends
  marked `unknown` while manifest publishes `tested_versions`.
- **I/O evidence guide covers 3 of 7 fixtures** (N-07). Phase 3.4.
- **No cross-interface comparison** (D-11). Phase 4.3.
- **No object index or symbol alias registry** (D-12). Phase 4.1–4.2.

### Process layer
- **No CI/CD or pre-commit hooks** (D-30): beyond benchmark parity.
- **Line-ending drift** (AR-06): 3 files have mixed endings at HEAD.
  `.gitattributes` now protects examples; broader normalization pending.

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

## Release criteria (not yet met)

- [ ] Phase 3 exit gate: golden fixtures, provenance, troubleshooting catalog
- [ ] Phase 4 exit gate: object index, symbol aliases, cross-interface comparison
- [ ] Phase 5 exit gate: independent QA/QC PASS + architect PASS + owner acceptance
- [ ] All `known_gaps` above either resolved or explicitly accepted by owner

---

*This is a living document. It will be finalized at Phase 5 release acceptance.*
