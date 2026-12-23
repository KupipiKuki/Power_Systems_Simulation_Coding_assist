#!/usr/bin/env python3
"""Entry point wrapper for the ParaEMT two-area EMT fixture.

This fixture requires an upstream checkout at a pinned commit.
This wrapper verifies the checkout and provides reproduction instructions.

Usage:
    python run_upstream.py --checkout /path/to/ParaEMT_public
    python run_upstream.py --verify-only

The upstream repository must be cloned at the pinned commit:
    git clone https://github.com/NatLabRockies/ParaEMT_public
    cd ParaEMT_public
    git checkout d79d735a4a587d56c5b88187d1a499195b6b2b84

See PROVENANCE.md in this directory for full reproduction instructions.
Validation record: validation.json (status: partial — see status_reason).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

PINNED_COMMIT = "d79d735a4a587d56c5b88187d1a499195b6b2b84"
UPSTREAM_URL = "https://github.com/NatLabRockies/ParaEMT_public"
DRIVER = "main_step1_simulation.py"


def verify_checkout(checkout: Path) -> tuple[bool, str]:
    """Verify the checkout is at the pinned commit."""
    if not checkout.is_dir():
        return False, f"directory not found: {checkout}"
    driver = checkout / DRIVER
    if not driver.is_file():
        return False, f"driver not found: {driver}"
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
    return True, f"checkout verified at {PINNED_COMMIT}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path, help="path to ParaEMT_public checkout")
    parser.add_argument("--verify-only", action="store_true", help="verify checkout without running")
    args = parser.parse_args()

    print("ParaEMT two-area EMT fixture — upstream checkout wrapper")
    print(f"Pinned commit: {PINNED_COMMIT}")
    print(f"Upstream:      {UPSTREAM_URL}")
    print()

    if not args.checkout:
        print("No --checkout provided. To reproduce this fixture:")
        print()
        print(f"  git clone {UPSTREAM_URL}")
        print(f"  cd ParaEMT_public")
        print(f"  git checkout {PINNED_COMMIT}")
        print(f"  pip install -r requirements.txt  # Python 3.11")
        print(f"  python {DRIVER}")
        print()
        print("Then run this wrapper with --checkout /path/to/ParaEMT_public")
        print()
        print("Recorded validation status: partial")
        print("  - Execution and settled waveforms: passed")
        print("  - Near-trip waveform (50ms after trip): failed (77.5% peak delta)")
        print("  See validation.json status_reason for full details.")
        return 0

    ok, message = verify_checkout(args.checkout)
    print(f"Checkout verification: {'PASS' if ok else 'FAIL'} — {message}")
    if not ok:
        return 1

    if args.verify_only:
        return 0

    print()
    print("To execute the simulation, run from the checkout directory:")
    print(f"  cd {args.checkout}")
    print(f"  python {DRIVER}")
    print()
    print("Compare results against validation.json recorded values.")
    print("NOTE: This fixture is status=partial. Near-trip accuracy is unresolved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
