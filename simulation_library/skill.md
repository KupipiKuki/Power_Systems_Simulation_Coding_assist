# Simulation coding assistant instructions

## Scope and routing

- MATLAB and Simulink: scripts, model construction, parameterization, execution, logging, and results.
- Simscape Electrical: electrical physical networks, controls, solver configuration, and transient analysis.
- DPsim and ParaEMT: power-system electromagnetic transient simulation, initialization, events, and output. DPsim also supports dynamic phasors.
- PySpice: small circuit models driven from Python and supported SPICE backends.
- Meep and openEMS: spatial electromagnetic field modeling with time-domain discretization.
- mufem: Python-driven finite-element electromagnetics and multiphysics.

These tools use different interfaces, physical models, solvers, units, and outputs. Route to exact platform and version. An EMT network simulation, a dynamic phasor envelope, an electrical circuit transient, and a spatial field simulation require different interpretation.

## Evidence workflow

1. Identify target product, release, host OS, language, installed dependencies, and requested study. Ask for missing context when it determines correctness.
2. Locate primary references in references/sources.json, then inspect the exact version-specific API documentation, source, or product example. The searchable catalog includes Simscape and Simulink pilot records. Use the source inventory for tools without catalog records.
3. Record exact names, arguments, units, conventions, solver controls, constraints, provenance, and version boundaries. Mark gaps explicitly.
4. For network transients, document initialization, reference nodes, phase representation, time step, events, models and waveform interpretation.
5. For fields, document geometry and material units, mesh or grid resolution, boundaries, excitations, simulation length, and convergence.
6. For Simscape, distinguish physical network blocks, solver configuration, releases, and licensing. Historical Specialized Power Systems workflows are version-specific.
7. Validate at the strongest available level, recording environment, inputs, output and observed results. Report unexecuted examples and missing runtime access plainly.

## Simulation I/O and evidence

Put the exact backend and wrapper versions, input and output types, axes,
units, reference directions, and solver settings in model-visible
instructions. Record separate behavior for missing fields or channels,
empty traces, explicit nulls, and non-finite values such as NaN. State the
validation and error behavior before consuming a trace. Include status
and a named verification record with the example.

Use the [simulation I/O guide](../docs/workflows/simulation_io_evidence.md)
to identify the available fixture evidence and the handoff to the
companion power-flow catalogs.

## Shared analysis

Map power-flow operating points to dynamic model inputs explicitly: topology, phases, voltage bases, reference angle, signs, units, setpoints, and steady-state initialization. Compare simulations using the same reference direction and sampling interval. Distinguish waveform quantities from phasors and specify RMS, peak, or instantaneous values. Do not infer that matching results prove independent numerical validation when tools share a backend.

For a catalog lookup with cited references, run the following from the repository root.

    python simulation_library/tools/search_catalogs.py addConnection --tool simscape-electrical --type api

See docs/implementation_plan.md for implementation phases and the companion power-system assistant for MATPOWER, pandapower, and PyPSA.
