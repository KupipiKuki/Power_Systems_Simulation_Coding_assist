# Provenance — Simscape Electrical RC fixture

## Upstream source
- **Documentation:** MathWorks Simscape Electrical R2026b online docs
- **Key references:**
  - `simscape.addConnection` (introduced R2025a)
  - Foundation Electrical blocks (Resistor, Capacitor, Electrical Reference)
  - Solver Configuration, Controlled Voltage Source, Voltage Sensor
  - Simulink-PS / PS-Simulink Converters
- **License:** Original work; MathWorks documentation is link-only

## This fixture
- **File:** `run_simscape_rc.m` — original work
- **Source SHA-256:** `a55662f505b05eb4f3dea28f05d2f7a9513203d94405e767bbd17077dd915666` (blob-level pin)
- **Validation record:** `validation.json` (schema v1.1.0, status: `passed`)
- **Attested environment:** MATLAB R2026a Update 2 (26.1.0.3251617), Windows x64
- **Attestation date:** 2026-12-19
- **Installation corroborated by:** architect Round 1 via `VersionInfo.xml`

## Artifact waiver (N-05, owner decision 6)
- `simscape_rc_pilot.slx` (65754 bytes, SHA-256 `9c4b21c0…`) — **not vendored**
- `simscape_rc_results.mat` (13125 bytes, SHA-256 `6774e6a1…`) — **not vendored**
- **Disposition:** Owner decided to keep waiver. Binary artifacts available
from owner on request. SHA-256 pins allow verification against owner-held copies.
- The `Observed-working` claim is defensible under explicit waiver disclosure
  (architect Round 1 assessment) but must not be quoted without the waiver.

## Verification
- Requires MATLAB R2025a+ with Simulink and Simscape licenses
- Run: `result = run_simscape_rc(outputDir)` in MATLAB
- Compares 605 samples against analytic RC response (20 mV tolerance)
- Independent waveform check: max error 9.923 µV
- Source inventory entries: `simscape-addconnection`, `simscape-capacitor`,
  `simscape-resistor`, `simscape-controlled-voltage-source`,
  `simscape-voltage-sensor`, `simscape-converters`,
  `simscape-simulinkps-converter`, `simulink-programmatic-modeling`,
  `simulink-to-workspace`
