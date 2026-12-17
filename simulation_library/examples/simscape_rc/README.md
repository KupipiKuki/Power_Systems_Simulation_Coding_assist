# Simscape Electrical RC transient pilot

## Scope and release

`run_simscape_rc.m` creates and simulates a first-order series-R/shunt-C circuit using Simscape Foundation Electrical blocks in a Simulink model. The example uses `simscape.addConnection`, introduced in R2025a, so the minimum intended release is MATLAB/Simulink/Simscape R2025a. The source pages consulted are the current R2026b online documentation as of 2026-12-17; the target installation release is not known. The script detects required installed products and licenses and refuses to overwrite its model or result files.

The example does not use historical Specialized Power Systems blocks. It uses `fl_lib` Foundation blocks, the `nesl_utility` converter and Solver Configuration blocks, and Simulink Step/To Workspace blocks. The source and component path/port/parameter details are linked through `simulation_library/references/sources.json` and `catalogs/records.json`.

## Circuit and analytic reference

- Ideal controlled voltage source: 0 V until 1 ms, then 1 V.
- Series resistor: 1 kOhm.
- Capacitor from resistor output to electrical reference: 1 uF.
- Capacitor's positive port is the measured node; the negative port is ground.
- Initial capacitor voltage is expected to be 0 V; the script delays the step to 1 ms to establish the zero-input interval. The exact initial-target resolution and compatibility must be checked in the target MATLAB release.
- Time constant: `tau = R*C = 1 ms`.
- Simulation stop: 6 ms; variable-step `ode15s`, maximum step 10 us.

For ideal R and C, KCL gives `C*dVc/dt = (Vin - Vc)/R` after the step. Thus `Vc(t)=0` before the step and `Vin*(1-exp(-(t-tStep)/(R*C)))` after it. The script compares all logged samples with this independent analytic expression and passes when maximum absolute voltage error is no more than 20 mV (2% of the 1 V input). No independent numerical backend is involved in the analytic result.

## Run

In MATLAB R2025a or later with Simulink and Simscape licenses, add this directory to the MATLAB path and call:

```matlab
result = run_simscape_rc();
```

The function writes `simscape_rc_pilot.slx` and `simscape_rc_results.mat` beside the function. It stops before creating anything if the products/license are missing or either output file already exists. Inspect/revise the output directory argument to choose a fresh location.

## Evidence and status

Source review confirms library paths, port names, parameter names, required network reference/configuration blocks, programmatic construction/connection APIs, and data logging approach in official MathWorks docs. Static inspection confirms the function and evidence metadata are present. MATLAB was not found in PATH or `C:\Program Files\MATLAB`; no MATLAB installation, release, or license was established. The model has not been built or executed. This is an `Example-only` source-reviewed pilot, not observed-working. Exact target release compatibility, initial target behavior, solver behavior, and numerical tolerance remain unverified until the MATLAB run produces its validation record.
