# Power Systems Simulation Coding Assistant

An evidence-led assistant library for electrical system simulation, from power-system electromagnetic transients and dynamic phasors to circuits and electromagnetic fields.

## Project map

- [Agent instructions](AGENTS.md)
- [Implementation plan](docs/implementation_plan.md)
- [Library instructions](simulation_library/skill.md)
- [Manifest](simulation_library/manifest.json)
- [Source inventory](simulation_library/references/sources.json)

- [Simulation I/O and evidence](docs/workflows/simulation_io_evidence.md)

## Intended scope

- MATLAB, Simulink, and Simscape Electrical model construction and simulation.
- DPsim and ParaEMT power-system EMT and dynamic simulation.
- PySpice circuit simulation through its supported simulator backends.
- Meep and openEMS field simulation, and mufem finite-element multiphysics.

Release 0.1.0 records a scoped target-runtime workflow for each backend and the limits of each result. Use the [validation and reproduction guide](docs/backend_validation.md) and [feeder-to-transient mapping](docs/workflows/feeder_to_transient.md). The related MATPOWER, pandapower, and PyPSA assistant is at https://github.com/KupipiKuki/Power_Systems_Coding_Assist.
