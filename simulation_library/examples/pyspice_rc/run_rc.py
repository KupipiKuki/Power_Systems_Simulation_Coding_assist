"""Verify a finite-rise RC transient with PySpice and the shared ngspice backend."""

from importlib.metadata import version
import json

import numpy as np
from PySpice.Spice.Netlist import Circuit


def reference(times, tau, delay, rise):
    elapsed = np.maximum(times - delay, 0.0)
    ramp_time = np.minimum(elapsed, rise)
    ramp = (ramp_time + tau * np.expm1(-ramp_time / tau)) / rise
    after_ramp = 1.0 + (ramp - 1.0) * np.exp(-np.maximum(elapsed - rise, 0.0) / tau)
    return np.where(elapsed <= rise, ramp, after_ramp)


def run() -> dict:
    resistance, capacitance = 1000.0, 1e-6
    delay, rise, stop, step = 1e-3, 1e-6, 6e-3, 10e-6
    circuit = Circuit("First-order RC transient")
    circuit.PulseVoltageSource("step", "source", circuit.gnd, initial_value=0.0,
                               pulsed_value=1.0, delay_time=delay, rise_time=rise,
                               fall_time=rise, pulse_width=10e-3, period=20e-3)
    circuit.R("series", "source", "out", resistance)
    circuit.C("shunt", "out", circuit.gnd, capacitance)
    simulator = circuit.simulator(simulator="ngspice-shared")
    result = simulator.transient(step_time=step, end_time=stop, max_time=step)
    t, measured = np.asarray(result.time), np.asarray(result["out"])
    if (len(t) < 2 or t.shape != measured.shape or not np.all(np.isfinite(t))
            or not np.all(np.isfinite(measured)) or not np.all(np.diff(t) > 0)
            or not np.isclose(t[0], 0.0) or not np.isclose(t[-1], stop)):
        raise RuntimeError("Expected a complete, finite and strictly ordered transient")
    error = float(np.max(np.abs(measured - reference(t, resistance * capacitance, delay, rise))))
    if error > 0.002:
        raise RuntimeError(f"RC analytic waveform error {error:.6g} V exceeds 2 mV")
    return {"pyspice": version("PySpice"), "ngspice": simulator._ngspice_shared.ngspice_version,
            "samples": len(t), "max_error_V": error, "tolerance_V": 0.002}


if __name__ == "__main__":
    print(json.dumps(run()))
