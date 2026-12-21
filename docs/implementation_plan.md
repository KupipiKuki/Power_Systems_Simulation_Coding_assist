# Implementation plan

## Goal
Provide a versioned coding-assistant reference package with searchable, source-linked guidance and runnable examples for electrical simulation. Support network EMT, dynamic phasors, circuit transients, and spatial electromagnetic fields, keeping tool models and solver domains distinct.

## Release 0.1.0 closeout

- Foundation package and retrieval checks passed. Every observed-working record links to its evidence file.
- Simscape RC passed on R2026a Update 2 with an independently checked waveform.
- DPsim EMT RC passed at two fixed time steps. Use the upstream domain comparison for dynamic-phasor mode.
- ParaEMT serial two-area execution passed at both step sizes. The near-trip voltage comparison remains open for accuracy qualification.
- PySpice/ngspice RC passed its finite-rise analytic comparison. The tested backend reported compatibility warnings.
- Meep vacuum and openEMS patch fixtures passed their respective flux-balance and mesh comparison checks. The mufem charged-cube case ran and exported fields with a recorded energy observable.
- The companion feeder operating-point mapping is documented. A coupled or fully mapped EMT run remains outside this release's evidence.

See the [runtime matrix and reproduction guide](backend_validation.md) for exact versions and limits.

## Simulation I/O documentation

Use the [simulation I/O guide](workflows/simulation_io_evidence.md) to
record source and target quantities, edge handling, and executable
verification for future backend and feeder-transfer work. The existing
backend receipts retain their fixture-level scope.

## Evidence levels
Official-current, Official-versioned, Observed-working, Observed-export, Example-only, Inferred, and Unverified. Observed-working requires a reproducible target run. Catalog presence is not runtime validation.
