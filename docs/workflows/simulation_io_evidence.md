# Simulation I/O and evidence

Use the target package and host record for the requested solver. When the
task starts with a MATPOWER, pandapower, or PyPSA study, use the companion
skill to verify the exact callable, result fields, and operating-point
availability. Then use the simulation backend's own evidence for the
transient run. [Companion skill repository](https://github.com/KupipiKuki/Power_Systems_Coding_Assist) ·
[Feeder-to-transient mapping](feeder_to_transient.md) · [Backend validation](../backend_validation.md)

## Describe the interface

For code generation, put the relevant requirements in the function
header, docstring, or task instructions. Record the source and target
version, runtime, dependency versions, solver settings, and verification
reference.

| Boundary | Record before generating code |
| --- | --- |
| Power-flow input | Solve and connectivity status, bus or component IDs, snapshot labels, voltage basis, phase or RMS convention, reference angle, power units and signs. |
| Simulation input | Model and backend, initial conditions, geometry or circuit units, event times, stop time, and solver step or output sampling policy. |
| Simulation output | Time and channel axes, expected lengths and types, time and quantity units, sign or reference direction, termination status, and comparison tolerance. |

Record the actual policy for each missing, empty, null, and NaN case.
An omitted input can use a documented default. An explicitly supplied
null has its own rule. For waveform comparisons in the checked RC
fixtures, a missing required channel, empty waveform, or non-finite
sample leaves the comparison without a usable trace. Check channel
length and sample order before calculating error. Any resampling,
imputation, or unit conversion used by a workflow needs an explicit
rule and supporting evidence.

Use the fixture's recorded status and evidence to label the result.
A source reference establishes the documented interface. A solver
replay establishes behavior for its tested profile. For new NCM
admission, capture the applicable requirements and executable checks
using `ncm_platform/docs/NCM_IO_CONTRACT_STANDARD.md` in the
[NCM Platform checkout](https://github.com/KupipiKuki/LLM_to_NCM_Platform).

## Existing fixture evidence

All 7 fixtures have schema-valid validation records (v1.1.0). Status vocabulary:
`passed` | `partial` | `failed` | `not-run`.

| Fixture | Status | Verified boundary |
| --- | --- | --- |
| Simscape RC | `passed` | MATLAB R2026a Update 2 with Simulink and Simscape. Independent checks re-read the three MAT arrays, covered all 605 finite time-ordered samples, and compared capacitor voltage in volts against a 20 mV tolerance. Artifacts (`.slx`, `.mat`) pinned by SHA-256 but not vendored — explicit waiver recorded (N-05, decision 6). [Receipt](../../simulation_library/examples/simscape_rc/validation.json) · [Provenance](../../simulation_library/examples/simscape_rc/PROVENANCE.md) |
| DPsim RC | `passed` | DPsim 1.3.0 with CPython 3.14.0 on Windows x64. Two fixed-step EMT runs (20 µs, 10 µs) checked load voltage in volts against the 50 Hz analytic response after the first 20 ms. [Receipt](../../simulation_library/examples/dpsim_rc/validation.json) · [Provenance](../../simulation_library/examples/dpsim_rc/PROVENANCE.md) |
| PySpice RC | `passed` | PySpice 1.5 and ngspice 45.2 on Ubuntu WSL. The fixture checks the paired time and voltage arrays for matching shapes, completeness, finite values, and ordered time before the 2 mV waveform comparison. Backend compatibility warnings recorded. [Receipt](../../simulation_library/examples/pyspice_rc/validation.json) · [Provenance](../../simulation_library/examples/pyspice_rc/PROVENANCE.md) |
| ParaEMT two-area | `partial` | ParaEMT @ `d79d735a` with CPython 3.11.18 on Windows x64. Execution and settled-waveform comparison passed (pre-event 0.063%, post-settling 0.194%). Near-event comparison failed (77.5% peak delta in 50 ms after generator trip). Use for execution and settled-waveform regression only. No in-repo entry point — upstream checkout required (N-06). [Receipt](../../simulation_library/examples/paraemt_two_area/validation.json) · [Provenance](../../simulation_library/examples/paraemt_two_area/PROVENANCE.md) |
| Meep vacuum | `passed` | Meep 1.29.0 with CPython 3.14.4 on Ubuntu WSL. Flux balance between two monitor planes at resolutions 20 and 40 (1% tolerance; observed imbalance < 4e-7). Version source gap: no 1.29.0-specific inventory source (N-08). [Receipt](../../simulation_library/examples/meep_vacuum/validation.json) · [Provenance](../../simulation_library/examples/meep_vacuum/PROVENANCE.md) |
| openEMS patch | `passed` | openEMS 0.37.0 / CSXCAD 0.7.0 with CPython 3.14.0 on Windows x64 MSVC bundle. S11 input reflection compared at two mesh resolutions (20 and 26 cells/wavelength); relative dip shift 0.409% (5% tolerance). Tutorial and bundle pinned by SHA-256. Far-field validation outside fixture scope. [Receipt](../../simulation_library/examples/openems_patch/validation.json) · [Provenance](../../simulation_library/examples/openems_patch/PROVENANCE.md) |
| mufem charged-cube | `passed` | mufem 0.8.63 Community with CPython 3.14.0 on Windows x64. Upstream case execution and field export passed. Regression observable: electric energy 4.42709e-13 J (shipped mesh: 1195 elements, 350 vertices). Mesh convergence remains open — no mesh-refinement claim. No in-repo entry point — upstream checkout required (N-06). [Receipt](../../simulation_library/examples/mufem_charged_cube/validation.json) · [Provenance](../../simulation_library/examples/mufem_charged_cube/PROVENANCE.md) |

The full feeder-to-EMT transfer still needs a target run. Its evidence
should identify the source operating point and validate the mapped
initial voltage, angle, and power quantities before the first disturbance.
