#!/usr/bin/env python3
"""Entry point wrapper for the mufem charged-cube electrostatics fixture.

This fixture requires an upstream checkout at a pinned commit.
This wrapper verifies the checkout and provides reproduction instructions.

Usage:
    python run_upstream.py --checkout /path/to/mufem
    python run_upstream.py --verify-only

The upstream repository must be cloned at the pinned commit:
    git clone https://github.com/Raiden-Numerics/mufem
    cd mufem
    git checkout e4f953c5e39cb8e32a25bc8edee52884a144082a

See PROVENANCE.md in this directory for full reproduction instructions.
Validation record: validation.json (status: passed — execution + regression
observable only; mesh convergence remains open).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

PINNED_COMMIT = "e4f953c5e39cb8e32a25bc8edee52884a144082a"
UPSTREAM_URL = "https://github.com/Raiden-Numerics/mufem"
CASE_DIR = "Examples/Quick_Start_Charged_Cube"
CASE_FILES = ["case.py", "cube.msh", "setup.py", "README.md"]


def verify_checkout(checkout: Path) -> tuple[bool, str]:
    """Verify the checkout is at the pinned commit with expected case files."""
    if not checkout.is_dir():
        return False, f"directory not found: {checkout}"
    case_path = checkout / CASE_DIR
    if not case_path.is_dir():
        return False, f"case directory not found: {case_path}"
    missing = [f for f in CASE_FILES if not (case_path / f).is_file()]
    if missing:
        return False, f"missing case files: {missing}"
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(checkout),
            capture_output=True,
            text=True,
            timeout=10,
        )
        actual = result.stdout.strip()
        if actual != PINNED_COMMIT:
            return False, f"commit mismatch: expected {PINNED_COMMIT}, got {actual}"
    except (subprocess.TimeoutExpired, OSError) as exc:
        return False, f"git check failed: {exc}"
    return True, f"checkout verified at {PINNED_COMMIT}, case files present"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, help="path to mufem checkout")
    parser.add_argument("--verify-only", action="store_true", help="verify checkout without running")
    args = parser.parse_args()

    print("mufem charged-cube electrostatics fixture — upstream checkout wrapper")
    print(f"Pinned commit: {PINNED_COMMIT}")
    print(f"Upstream:      {UPSTREAM_URL}")
    print(f"Case:          {CASE_DIR}")
    print()

    if not args.checkout:
        print("No --checkout provided. To reproduce this fixture:")
        print()
        print(f"  git clone {UPSTREAM_URL}")
        print(f"  cd mufem")
        print(f"  git checkout {PINNED_COMMIT}")
        print(f"  pip install mufem==0.8.63")
        print(f"  cd {CASE_DIR}")
        print(f"  python case.py")
        print()
        print("Then run this wrapper with --checkout /path/to/mufem")
        print()
        print("Recorded validation status: passed")
        print("  - Execution and field export: passed")
        print("  - Regression observable: electric energy = 4.42709e-13 J")
        print("  - Mesh convergence: open (no mesh-refinement claim)")
        return 0

    ok, message = verify_checkout(args.checkout)
    print(f"Checkout verification: {'PASS' if ok else 'FAIL'} — {message}")
    if not ok:
        return 1

    if args.verify_only:
        return 0

    print()
    print("To execute the case, run from the case directory:")
    print(f"  cd {args.checkout / CASE_DIR}")
    print(f"  python case.py")
    print()
    print("Expected regression observable: electric energy = 4.42709e-13 J")
    print("(applies to shipped mesh: 1195 elements, 350 vertices)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
