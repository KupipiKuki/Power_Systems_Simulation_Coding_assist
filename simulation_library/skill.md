# Simulation Library Instructions

**Authority:** This is the authoritative instruction document for the simulation
library. The root `SKILL.md` is a router only — when the two differ, this
document wins. **Status:** `released` (v1.0.0) — see `manifest.json` and
`docs/implementation_plan.md`.

## 1. Scope and routing

| Backend | Domain | What this library covers |
|---|---|---|
| MATLAB / Simulink | Numerical computing, block diagrams | Scripts, model construction, parameterization, execution, logging |
| Simscape Electrical | Physical network modeling | Electrical networks, controls, solver configuration, transient analysis |
| DPsim | Power-system EMT + dynamic phasors | Initialization, events, output, domain comparison |
| ParaEMT | Power-system EMT (parallel) | Serial/parallel execution, time-step refinement, event handling |
| PySpice | Circuit simulation (SPICE backends) | Small circuit models, ngspice backend, transient analysis |
| Meep | Spatial EM fields (FDTD) | Geometry, materials, boundaries, flux monitoring |
| openEMS | Spatial EM fields (FDTD) | Patch antennas, S-parameters, mesh refinement |
| mufem | Finite-element multiphysics | Electrostatics, mesh convergence, field export |

These tools use different interfaces, physical models, solvers, units, and
outputs. **Route to exact platform and version.** An EMT network simulation, a
dynamic phasor envelope, an electrical circuit transient, and a spatial field
simulation require different interpretation. Do not conflate them.

## 2. Evidence workflow

When assisting with any backend:

1. **Identify** target product, release, host OS, language, installed
   dependencies, and requested study. Ask for missing context when it
   determines correctness.
2. **Locate** primary references in `references/sources.json`, then inspect
   the exact version-specific API documentation, source, or product example.
3. **Record** exact names, arguments, units, conventions, solver controls,
   constraints, provenance, and version boundaries. Mark gaps explicitly.
4. **Validate** at the strongest available level. Record environment, inputs,
   outputs, and observed results. Report unexecuted examples plainly.

### Domain-specific recording requirements

- **Network transients (DPsim, ParaEMT, Simscape):** Document initialization,
  reference nodes, phase representation, time step, events, models, and
  waveform interpretation.
- **Fields (Meep, openEMS, mufem):** Document geometry and material units,
  mesh or grid resolution, boundaries, excitations, simulation length, and
  convergence.
- **Circuits (PySpice):** Document netlist structure, backend version,
  initial conditions, and analysis type.
- **Simscape:** Distinguish physical network blocks from Simulink signal
  blocks. Keep Simscape Electrical and historical Specialized Power Systems
  version boundaries explicit. `simscape.addConnection` requires R2025a+.

## 3. Evidence levels

| Label | When to use |
|---|---|
| `Official-current` | Current official documentation, URL + access date recorded |
| `Official-versioned` | Pinned to a specific release, tag, or commit |
| `Observed-working` | Reproduced run with schema-validated `validation.json` |
| `Observed-export` | Value captured from an actual export artifact |
| `Example-only` | Inspected but not executed |
| `Inferred` | Provisional — must be upgraded or removed |
| `Unverified` | Open question — exclude from generated code |

**Critical rule:** `Observed-working` requires a committed example file, a
reproducible run, a schema-validated `validation.json` with environment block
and `review_date`, and a date. Catalog presence is not runtime validation.
Since Phase 2 (commit `236092b`), `validation.schema.json` governs all
validation records and `check_package.py` enforces the closed status
vocabulary. Records carrying `Observed-working` without a schema-valid
validation record fail the package check.

**Record status convention:** `verified-runtime` means a schema-valid
validation record exists — it does **not** mean all checks passed. A record
can be `verified-runtime` while its validation status is `partial` (e.g.,
ParaEMT: execution and settled waveforms passed, near-trip comparison
failed). Always read the validation record's `status` and `status_reason`
before consuming runtime evidence.

## 4. Simulation I/O and evidence

When writing code that consumes or produces simulation data:

- Record exact backend and wrapper versions, input and output types, axes,
  units, reference directions, and solver settings in model-visible
  instructions.
- Record separate behavior for missing fields, empty traces, explicit nulls,
  and non-finite values (NaN).
- State validation and error behavior before consuming a trace.
- Include status and a named verification record with each example.

See `docs/workflows/simulation_io_evidence.md` for the full I/O contract
guide. **Caveat:** as of QA/QC Round 1 (N-07), that document covers only 3 of
7 fixtures. Treat it as incomplete.

## 5. Shared analysis

When mapping power-flow operating points to dynamic model inputs:

- Map topology, phases, voltage bases, reference angle, signs, units,
  setpoints, and steady-state initialization explicitly.
- Compare simulations using the same reference direction and sampling interval.
- Distinguish waveform quantities from phasors; specify RMS, peak, or
  instantaneous values.
- Do not infer that matching results prove independent numerical validation
  when tools share a backend.

See `docs/workflows/feeder_to_transient.md` for the feeder-to-EMT mapping
guide. **Caveat:** the full feeder-to-EMT transfer has not been executed.

## 6. Known gaps

Do not overstate what this library currently supports. Validation records are
now schema-governed (Phase 2, commit `236092b`); the gaps below are the
remaining open items:

- **Simscape artifacts absent** (N-05): The Simscape RC `validation.json` pins
  `.slx` and `.mat` files not present in the repository. Explicit `in_repo:
  false` waivers with reasons are recorded; the `Observed-working` claim is
  defensible under disclosure but must not be quoted without the waiver until
  Phase 3.1 vendors or re-scopes the artifacts.
- **2 examples not runnable in-repo** (N-06): `paraemt_two_area` and
  `mufem_charged_cube` have no entry point — upstream checkout required.
- **ParaEMT near-trip discrepancy** (D-22, reclassified `partial` in Phase 2):
  77.5% peak difference near the generator trip. Use for execution and
  settled-waveform regression only. The validation record carries `status:
  "partial"` with a full `status_reason`.
- **Environment inventory contradicts manifest** (D-14): 6 of 7 backends
  marked `unknown` in `environment_inventory.json` while `manifest.json`
  publishes `tested_versions` for all 7.
- **No golden fixtures** (D-09): No regression baseline exists.
- **No troubleshooting catalog** (D-10): Known failure modes undocumented.

See `docs/implementation_plan.md` for the remediation schedule.

## 7. Tools

| Tool | Purpose | State |
|---|---|---|
| `tools/check_package.py` | Schema subset checker — now enforces `validation.schema.json` closed vocabulary, conditional requirements, and artifact integrity | Active — full jsonschema replacement planned (Phase 2.2) |
| `tools/search_catalogs.py` | Catalog search with citations | Active — `--check` mode planned |

Run from repository root:

```
python simulation_library/tools/check_package.py
python simulation_library/tools/search_catalogs.py <query> [--tool <name>] [--type <record_type>]
```

## 8. Companion projects

- **Power-flow (MATPOWER, pandapower, PyPSA):**
  `https://github.com/KupipiKuki/Power_Systems_Coding_Assist`
- **NCM platform I/O contract:**
  `https://github.com/KupipiKuki/LLM_to_NCM_Platform`
