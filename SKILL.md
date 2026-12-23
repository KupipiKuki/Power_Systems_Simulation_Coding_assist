---
name: power-systems-simulation-coding
description: Evidence-led coding assistance for MATLAB, Simulink, Simscape Electrical, DPsim, ParaEMT, PySpice, Meep, openEMS, and mufem electrical simulation workflows. Use when writing, reviewing, or debugging code for any of these simulation backends.
---

# Power Systems Simulation Coding Assistant

## Routing

Read in this order:

1. **`AGENTS.md`** — repository instructions and evidence rules
2. **`simulation_library/skill.md`** — substantive library instructions (authoritative)
3. **`simulation_library/manifest.json`** — current status, tested versions, known gaps
4. **`docs/implementation_plan.md`** — phase state, owner decisions, current work

## Current status

**Manifest status: `draft`** — this library is not yet released. Independent
QA/QC Round 1 returned FAIL on the prior release claim. See
`docs/handoffs/QA_QC_Round1_Report.md` for findings and
`docs/implementation_plan.md` for the remediation plan.

## Quick start

For catalog lookup with cited references, run from the repository root:

```
python simulation_library/tools/search_catalogs.py addConnection --tool simscape-electrical --type api
```

For backend validation status and reproduction instructions, see
`docs/backend_validation.md`. For simulation I/O and evidence requirements,
see `docs/workflows/simulation_io_evidence.md`.

## Evidence rule

Do not call an example `Observed-working` without a schema-validated
`validation.json` recording a reproducible run. Catalog presence is not
runtime validation. When uncertain, mark `Unverified` and say so plainly.
