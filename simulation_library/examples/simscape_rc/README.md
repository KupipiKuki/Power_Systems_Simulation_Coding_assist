# Simscape Electrical RC transient pilot

## Scope and release

`run_simscape_rc.m` creates and simulates a first-order series-R/shunt-C circuit using Simscape Foundation Electrical blocks in a Simulink model. The example uses `simscape.addConnection`, introduced in R2025a, so the minimum intended release is MATLAB/Simulink/Simscape R2025a. The source pages consulted are the current R2026b online documentation as of 2026-12-17; the observed target run used MATLAB R2026a Update 2. The script detects required installed products and licenses and refuses to overwrite its model or result files.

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

In MATLAB R2025a or later with Simulink and Simscape licenses, switch to this example directory and record the output of the preflight commands.

```matlab
ver
which simscape.addConnection -all
checkcode('run_simscape_rc.m', '-id')
outputDir = tempname;
result = run_simscape_rc(outputDir);
disp(jsonencode(result));
```

The function writes the model and results to the fresh output directory. If verification passes, retain the model, the MAT results, the printed result, and the preflight output together. On failure, capture the MATLAB error identifier and message.

## Evidence and status

The owner ran the corrected example in MATLAB R2026a Update 2 after changing the PS-Simulink Converter port from `PS` to `input`. The 605-sample waveform passed the 20 mV tolerance. An independent check of the saved MAT arrays reproduced a maximum error of 9.923 µV. The observed-working result applies to the tested release. [Validation record](validation.json)
