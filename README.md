# Power Systems Simulation Coding Assistant

An evidence-led assistant library for electrical system simulation, from power-system electromagnetic transients and dynamic phasors to circuits and electromagnetic fields.

> **Status: `draft`** — Independent QA/QC Round 1 returned FAIL on the prior release claim. See [QA/QC Round 1 report](docs/handoffs/QA_QC_Round1_Report.md) and [implementation plan](docs/implementation_plan.md) for the remediation schedule.

## Project map

### Governance
- [Agent instructions](AGENTS.md)
- [Implementation plan](docs/implementation_plan.md) — phases, gates, owner decisions
- [QA/QC Round 1 handoff](docs/handoffs/QA_QC_Round1_Handoff.md) — defect register and recommendations
- [QA/QC Round 1 report](docs/handoffs/QA_QC_Round1_Report.md) — independent review findings
- [QA/QC template](docs/handoffs/QA_QC_Template.md) — reusable review template

### Library
- [Skill manifest](SKILL.md) — Vibe skill entry point (router)
- [Library instructions](simulation_library/skill.md) — authoritative guidance
- [Manifest](simulation_library/manifest.json) — status, tested versions, known gaps
- [Source inventory](simulation_library/references/sources.json) — 35 cited sources
- [Catalog records](simulation_library/catalogs/records.json) — 11 API/component/example records
- [Environment inventory](simulation_library/environment_inventory.json) — detected runtimes
- [Schemas](simulation_library/schemas/) — record, source, and validation schemas

### Documentation
- [Backend validation guide](docs/backend_validation.md) — per-backend runtime evidence
- [Simulation I/O and evidence](docs/workflows/simulation_io_evidence.md) — I/O contract guide
- [Feeder-to-transient mapping](docs/workflows/feeder_to_transient.md) — operating-point handoff

### Examples and tools
- [Examples](simulation_library/examples/) — 7 backend fixtures with validation records
- [Tools](simulation_library/tools/) — package checker and catalog search

### Archive
- [Void documents](archive/README.md) — superseded plans and skill files (provenance only)

## Intended scope

- MATLAB, Simulink, and Simscape Electrical model construction and simulation.
- DPsim and ParaEMT power-system EMT and dynamic simulation.
- PySpice circuit simulation through its supported simulator backends.
- Meep and openEMS field simulation, and mufem finite-element multiphysics.

Each backend has a scoped target-runtime workflow with recorded limits. Use the [validation and reproduction guide](docs/backend_validation.md) and [feeder-to-transient mapping](docs/workflows/feeder_to_transient.md). The related MATPOWER, pandapower, and PyPSA assistant is at https://github.com/KupipiKuki/Power_Systems_Coding_Assist.
