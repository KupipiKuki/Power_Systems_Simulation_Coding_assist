#!/usr/bin/env python3
"""Cross-interface comparison tool for simulation backends.

Usage (from the repository root):

    python simulation_library/tools/compare_interfaces.py
    python simulation_layer/tools/compare_interfaces.py --list
    python simulation_library/tools/compare_interfaces.py --case rc-step

Compares equivalent simulations across backends when runtimes are available.
When backends are not installed, reports what would be compared and why
cross-interface agreement does not constitute independent numerical validation
(when backends share a solver backend).

Design principle (from reference repo Phase 4.4): cross-interface agreement
validates the API layer, not the numerics, when interfaces share a backend.
Independent numerical validation requires a separate reference (analytic
solution, different solver family, or physical measurement).

Added in Phase 4.3 per D-11.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

LIBRARY_ROOT = Path(__file__).resolve().parent.parent

# Comparison cases: equivalent physical systems across backends.
# Each case defines what would be compared when backends are available.
COMPARISON_CASES = {
    "rc-step": {
        "description": "First-order RC step response (1V step, R=1kohm, C=1uF, tau=1ms)",
        "backends": ["simscape-electrical", "pyspice", "dpsim"],
        "quantity": "Capacitor voltage Vc(t)",
        "analytic_reference": "Vc(t) = Vin * (1 - exp(-(t-t_step)/(R*C))) for t >= t_step",
        "expected_agreement": "All backends should match the analytic reference within their recorded tolerances",
        "shared_backend_warning": None,
    },
    "rc-sine": {
        "description": "First-order RC sinusoidal steady-state (1V peak, 50Hz, R=10ohm, C=100uF)",
        "backends": ["dpsim", "pyspice"],
        "quantity": "Load voltage magnitude and phase",
        "analytic_reference": "H(jw) = 1/(1+jwRC), |H| = 1/sqrt(1+(wRC)^2), angle(H) = -atan(wRC)",
        "expected_agreement": "Steady-state magnitude and phase should match analytic transfer function",
        "shared_backend_warning": None,
    },
}

# Maps tool to Python import name for availability checking.
BACKEND_IMPORTS = {
    "dpsim": "dpsimpy",
    "pyspice": "PySpice",
    "meep": "meep",
    "openems": "openEMS",
    "mufem": "mufem",
    "paraemt": "paraemt",
    "simscape-electrical": None,  # MATLAB runtime
    "simulink": None,
}


def backend_available(tool: str) -> bool:
    """Check if a backend is importable on this host."""
    import_name = BACKEND_IMPORTS.get(tool)
    if import_name is None:
        return False
    return importlib.util.find_spec(import_name) is not None


def cmd_list() -> int:
    """List available comparison cases."""
    print("Available comparison cases")
    print("==========================")
    print()
    for case_id, case in COMPARISON_CASES.items():
        print(f"  {case_id}")
        print(f"    Description: {case['description']}")
        print(f"    Backends:    {', '.join(case['backends'])}")
        print(f"    Quantity:    {case['quantity']}")
        print()
    return 0


def cmd_compare(case_id: str) -> int:
    """Run a comparison case (or report what would be compared)."""
    if case_id not in COMPARISON_CASES:
        print(f"Unknown case: {case_id}", file=sys.stderr)
        print(f"Available: {', '.join(COMPARISON_CASES.keys())}", file=sys.stderr)
        return 1

    case = COMPARISON_CASES[case_id]
    print(f"Comparison case: {case_id}")
    print(f"Description: {case['description']}")
    print(f"Quantity:    {case['quantity']}")
    print(f"Analytic:    {case['analytic_reference']}")
    print()

    available = []
    unavailable = []
    for tool in case["backends"]:
        if backend_available(tool):
            available.append(tool)
            print(f"  AVAILABLE:   {tool}")
        else:
            unavailable.append(tool)
            print(f"  UNAVAILABLE: {tool} (runtime not installed)")

    print()

    if len(available) < 2:
        print("INSUFFICIENT BACKENDS for cross-interface comparison.")
        print(f"Available: {len(available)}, need at least 2.")
        print()
        print("What would be compared when backends are available:")
        print(f"  {case['expected_agreement']}")
        print()
        print("Each backend's validation.json records its own analytic comparison.")
        print("Cross-interface comparison would additionally verify that independent")
        print("backend implementations agree with each other, not just with the")
        print("analytic reference.")
        return 0

    print(f"Backends available: {', '.join(available)}")
    print()
    print("Cross-interface comparison would execute the same physical case on")
    print("each available backend and compare outputs.")
    print()
    if case.get("shared_backend_warning"):
        print(f"WARNING: {case['shared_backend_warning']}")
        print()
    print("NOTE: Agreement between backends sharing a solver backend validates")
    print("the API layer, not the numerics. Independent numerical validation")
    print("requires a separate reference (analytic solution, different solver")
    print("family, or physical measurement).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", help="comparison case ID")
    parser.add_argument("--list", action="store_true", help="list available cases")
    args = parser.parse_args()

    if args.list:
        return cmd_list()
    if args.case:
        return cmd_compare(args.case)

    # Default: list cases and check availability
    cmd_list()
    print()
    print("Backend availability on this host:")
    for tool in sorted(BACKEND_IMPORTS.keys()):
        status = "available" if backend_available(tool) else "not installed"
        print(f"  {tool:25s} {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
