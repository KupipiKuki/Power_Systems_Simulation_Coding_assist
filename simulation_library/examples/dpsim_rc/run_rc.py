"""Run and check a single-phase EMT RC circuit using DPsim 1.3.0."""

import argparse
import csv
from importlib.metadata import version
import json
import math
from pathlib import Path

import dpsimpy as dp


def run(output: Path, step: float) -> dict:
    output.mkdir()
    dp.Logger.set_log_dir(str(output.resolve()))
    ground = dp.emt.SimNode.gnd
    source, load = dp.emt.SimNode("supply"), dp.emt.SimNode("load")
    voltage = dp.emt.ph1.VoltageSource("voltage")
    resistor = dp.emt.ph1.Resistor("resistor")
    capacitor = dp.emt.ph1.Capacitor("capacitor")
    frequency, resistance, capacitance = 50.0, 10.0, 100e-6
    voltage.set_parameters(V_ref=complex(1, 0), f_src=frequency)
    resistor.set_parameters(R=resistance)
    capacitor.set_parameters(C=capacitance)
    voltage.connect([ground, source])
    resistor.connect([source, load])
    capacitor.connect([load, ground])

    logger = dp.Logger("rc")
    logger.log_attribute("vin", "v", source)
    logger.log_attribute("vout", "v", load)
    sim = dp.Simulation("rc")
    sim.set_domain(dp.Domain.EMT)
    sim.set_system(dp.SystemTopology(frequency, [ground, source, load], [voltage, resistor, capacitor]))
    sim.set_time_step(step)
    sim.set_final_time(0.06)
    sim.add_logger(logger)
    sim.run()

    with (output / "rc.csv").open(newline="") as handle:
        rows = [(float(t), float(vin), float(vout)) for t, vin, vout in list(csv.reader(handle))[1:]]
    if (len(rows) < 2 or not all(math.isfinite(value) for row in rows for value in row)
            or not math.isclose(rows[-1][0], 0.06, abs_tol=step)
            or any(a[0] >= b[0] for a, b in zip(rows, rows[1:]))):
        raise RuntimeError("Expected complete, strictly time-ordered finite DPsim samples")
    angular = 2 * math.pi * frequency
    normalized = angular * resistance * capacitance
    settled = [row for row in rows if row[0] >= 0.02]
    drive_error = max(abs(vin - math.cos(angular * t)) for t, vin, _ in settled)
    error = max(abs(vout - math.cos(angular * t - math.atan(normalized))
                    / math.hypot(1.0, normalized)) for t, _, vout in settled)
    if drive_error > 2e-5 or error > 5e-4:
        raise RuntimeError(f"RC waveform mismatch: source={drive_error:.6g} V, load={error:.6g} V")
    return {"dpsim": version("dpsim"), "domain": "EMT", "step_s": step,
            "samples": len(rows), "max_drive_error_V": drive_error, "max_load_error_V": error}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="fresh directory for DPsim logs")
    parser.add_argument("--step", type=float, choices=(20e-6, 10e-6), default=20e-6)
    args = parser.parse_args()
    print(json.dumps(run(args.output, args.step)))
