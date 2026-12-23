# Workflow Guides

Index of workflow documentation for the Power Systems Simulation library.

## Available workflows

| Workflow | Description | Status |
|---|---|---|
| [Simulation I/O and evidence](simulation_io_evidence.md) | I/O contract guide: what to record at each boundary (power-flow input, simulation input, simulation output). Includes fixture evidence table for all 7 backends. | Complete (7/7 fixtures) |
| [Feeder-to-transient mapping](feeder_to_transient.md) | Maps power-flow operating points to EMT model inputs: topology, phases, voltage bases, reference angle, signs, units. | Documented; full transfer not yet executed |

## Related documentation

- [Backend validation guide](../backend_validation.md) — per-backend runtime evidence and reproduction instructions
- [Implementation plan](../implementation_plan.md) — phase state, owner decisions, remediation schedule
- [Release record](../release/README.md) — validation levels, known gaps, supported tasks

## Fixture provenance

Each example directory contains a `PROVENANCE.md` with upstream source,
pinned commits, licenses, attestation environment, and reproduction steps:

- `simulation_library/examples/dpsim_rc/PROVENANCE.md`
- `simulation_library/examples/pyspice_rc/PROVENANCE.md`
- `simulation_library/examples/meep_vacuum/PROVENANCE.md`
- `simulation_library/examples/openems_patch/PROVENANCE.md`
- `simulation_library/examples/paraemt_two_area/PROVENANCE.md`
- `simulation_library/examples/mufem_charged_cube/PROVENANCE.md`
- `simulation_library/examples/simscape_rc/PROVENANCE.md`

## Troubleshooting

Known failure modes and safe fixes are cataloged in
`simulation_library/references/troubleshooting.json` (8 entries).
Query with: `python simulation_library/tools/search_catalogs.py --check`
