"""Check flux conservation at two vacuum planes using Meep."""

import argparse
import json
import math

import meep as mp


def run(resolution):
    f = 0.5
    sim = mp.Simulation(cell_size=mp.Vector3(z=12),
                        boundary_layers=[mp.PML(2)], dimensions=1, resolution=resolution,
                        sources=[mp.Source(mp.GaussianSource(f, fwidth=0.3),
                                           component=mp.Ex, center=mp.Vector3(z=-3))])
    near = sim.add_flux(f, 0.0, 1, mp.FluxRegion(center=mp.Vector3(z=-1), direction=mp.Z))
    far = sim.add_flux(f, 0.0, 1, mp.FluxRegion(center=mp.Vector3(z=2), direction=mp.Z))
    sim.run(until_after_sources=65)
    first, second = mp.get_fluxes(near)[0], mp.get_fluxes(far)[0]
    if not all(math.isfinite(value) and value > 0 for value in (first, second)):
        raise RuntimeError(f"Expected forward finite flux, got {first!r}, {second!r}")
    imbalance = abs(second / first - 1)
    if imbalance > 0.01:
        raise RuntimeError(f"Vacuum flux imbalance {imbalance:.6g} exceeds 1%")
    return {"resolution_per_length": resolution, "near_flux": first,
            "far_flux": second, "relative_imbalance": imbalance}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resolution", type=int, choices=(20, 40), default=20)
    print(json.dumps(run(parser.parse_args().resolution)))
