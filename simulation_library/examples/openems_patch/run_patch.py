"""Replay two meshes of the 0.37.0 bundle's pinned patch-antenna tutorial."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

TUTORIAL_SHA256 = "0ceb3c94e8f95a54e9aeb70d440507ac5d5d03e7f90cd3f97cdef6b162a116dc"


def configure(source: str, output: Path, mesh: int) -> str:
    replacements = {
        "Sim_Path = os.path.join(tempfile.gettempdir(), 'Simp_Patch')": f"Sim_Path = {str(output)!r}",
        "C0/(f0+fc)/1e-3/20": f"C0/(f0+fc)/1e-3/{mesh}",
        "FDTD.Run(Sim_Path, cleanup=True)": "FDTD.Run(Sim_Path, numThreads=4)",
    }
    for before, after in replacements.items():
        if source.count(before) != 1:
            raise ValueError(f"Unexpected tutorial source for {before!r}")
        source = source.replace(before, after)
    code, marker, _ = source.partition("fig, axis = plt.subplots")
    if not marker:
        raise ValueError("Cannot isolate tutorial simulation and port readback")
    return code


def run(source: str, output: Path, mesh: int) -> dict:
    namespace = {}
    code = configure(source, output / f"mesh-{mesh}", mesh)
    exec(compile(code, "openEMS-0.37.0/Simple_Patch_Antenna.py", "exec"), namespace)
    f = np.asarray(namespace["f"])
    reflection = np.abs(np.asarray(namespace["s11"]))
    band = (f >= 1.5e9) & (f <= 2.9e9)
    values = reflection[band]
    if not values.size or not np.isfinite(values).all() or np.max(values) > 1.05:
        raise RuntimeError("Nonfinite or excessive in-band S11")
    index = int(np.argmin(values))
    return {"cells_per_wavelength": mesh, "dip_Hz": float(f[band][index]),
            "dip_dB": float(20 * np.log10(values[index]))}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", required=True, type=Path, help="folder containing openEMS.exe")
    parser.add_argument("--output", required=True, type=Path, help="fresh run output directory")
    args = parser.parse_args()
    raw = (args.bundle / "python/Tutorials/Simple_Patch_Antenna.py").read_bytes()
    if hashlib.sha256(raw).hexdigest() != TUTORIAL_SHA256:
        raise SystemExit("expected the official openEMS 0.37.0 MSVC bundle tutorial")
    source = raw.decode("utf-8-sig").replace("\r\n", "\n")
    args.output.mkdir()
    a, b = (run(source, args.output.resolve(), mesh) for mesh in (20, 26))
    shift = abs(a["dip_Hz"] - b["dip_Hz"]) / b["dip_Hz"]
    if min(a["dip_dB"], b["dip_dB"]) >= -10 or shift > 0.05:
        raise RuntimeError(f"Patch mesh comparison failed: {a}, {b}; shift={shift:.4g}")
    print(json.dumps({"runs": [a, b], "relative_dip_shift": shift}))


if __name__ == "__main__":
    main()
