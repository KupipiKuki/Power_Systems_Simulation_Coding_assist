# Implementation plan

## Goal
Provide a versioned coding-assistant reference package with searchable, source-linked guidance and runnable examples for electrical simulation. Support network EMT, dynamic phasors, circuit transients, and spatial electromagnetic fields, keeping tool models and solver domains distinct.

## Work packages and gates

1. **Foundation and source inventory — implemented; package/retrieval checks to be executed.** Deliver source and record schemas, source inventory with provenance, retrieval CLI, package checker, and environment inventory. Gate: package checker passes; negative schema/reference cases fail; search filters correctly and resolves citations.
2. **Simscape Electrical and Simulink RC pilot — passed on R2026a Update 2.** The owner ran the corrected model and saved 605 waveform samples. Independent comparison of the saved waveform with the analytic baseline passed. The [validation record](../simulation_library/examples/simscape_rc/validation.json) captures the scope, result and artifact checksums.
3. **DPsim pilot — open.** Pin release/revision and host dependencies. Build small EMT network with documented disturbance, initialization, time step, and output; test step sensitivity. Identify dynamic-phasor workflow separately. Gate: reproducible run and documented waveform/step comparison.
4. **ParaEMT pilot — open.** Pin repository commit, dependencies, supported input format, and execution environment. Reproduce a small official example with initialization and outputs. Gate: recorded input, command, outputs, and commit.
5. **PySpice pilot — open.** Pin PySpice and SPICE backend. Build RC/RLC transient and compare a measured quantity against analytic response. Gate: clean-environment run with backend/version and tolerance recorded.
6. **Field solvers — open.** Create independently checkable examples for Meep, openEMS, and mufem. Record geometry/material units, boundaries, excitation, mesh/grid, temporal/frequency controls, and convergence comparison. Keep each environment and license distinct. Gate: repeatable run and resolution/convergence evidence for each tool.
7. **Cross-tool workflows — open.** Document supported mapping from companion power-flow cases to dynamic/field representations. Check topology, phase model, voltage bases, signs, units, initialization, and operating point. Mark unsupported conversions explicitly. Gate: at least one documented mapped case with assumptions and independent checks.
8. **Release and audit — open.** Pin environments, add reproducible runners, numerical baselines/tolerances, negative checks, release notes, clean-install handoff, and validation records. Record target-application validation separately from source review and static checks. Gate: audit of each claimed workflow and documented MATLAB/Simulink license availability.

## Current status
Foundation package and search/check utilities are in place and previously validated using WinPython 3.14.7. The Simscape RC pilot has target-runtime evidence on R2026a Update 2. Validation of other simulation backends and other MATLAB releases remains open.

## Evidence levels
Official-current, Official-versioned, Observed-working, Observed-export, Example-only, Inferred, and Unverified. Observed-working requires a reproducible target run. Catalog presence is not runtime validation.
