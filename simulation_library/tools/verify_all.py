#!/usr/bin/env python3
"""Unified gate script — runs every verification command in sequence.

A single entry point so a reviewer cannot accidentally run a subset and
miss a failure. Reports per-command pass/fail and exits 0 only when
every gate passes.

Usage (from the repository root):

    python simulation_library/tools/verify_all.py
    python simulation_library/tools/verify_all.py --skip-enforcement   # fast mode

Gates (in order):

  1. check_package.py          fast subset enforcement (zero dependencies)
  2. validate_catalogs.py      full JSON Schema Draft 2020-12 validation
                               (requires jsonschema; see
                               requirements-validation.txt)
  3. search_catalogs.py --check catalog re-derivation and referential
                               integrity (D-20)
  4. run_fixtures.py           fixture SHA-256 pin + validation-record
                               verification (D-09/D-19)
  5. run_examples.py           example harness; reports skips honestly when
                               backends are not installed (D-18)
  6. compare_interfaces.py --list  cross-interface comparison case listing
                               (D-11)
  7. test_enforcement.py       automated negative tests proving every
                               enforcement path fires (Phase 5 §4.2)

Added in Phase 5 correctness coding pass. Gate 7 requires git for the
scratch-copy fixture test; gate 4 requires a git checkout for blob pinning.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from repo_utils import REPO_ROOT  # noqa: E402

# (tool, args, substrings that must appear in combined output)
GATES: list[tuple[str, list[str], list[str]]] = [
    ("check_package.py", [],
     ["Package check passed"]),
    ("validate_catalogs.py", [],
     ["13/13 files passed", "RESULT: PASS"]),
    ("search_catalogs.py", ["--check"],
     ["CHECK PASS"]),
    ("run_fixtures.py", [],
     ["Pins:    9/9 passed", "Records: 7/7 passed", "RESULT: PASS"]),
    ("run_examples.py", [],
     ["7 skipped"]),
    ("compare_interfaces.py", ["--list"],
     ["rc-step", "rc-sine"]),
    ("test_enforcement.py", [],
     ["RESULT: PASS"]),
]


def run_gate(tool: str, args: list[str]) -> subprocess.CompletedProcess:
    tool_path = TOOLS_DIR / tool
    return subprocess.run(
        [sys.executable, str(tool_path), *args],
        capture_output=True, text=True, cwd=str(REPO_ROOT),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-enforcement", action="store_true",
                        help="skip gate 7 (test_enforcement.py) for a fast run")
    args = parser.parse_args()

    gates = GATES[:-1] if args.skip_enforcement else GATES

    print("Unified verification gate")
    print("=========================")
    print(f"Repository: {REPO_ROOT}")
    print(f"Gates: {len(gates)}" + (" (enforcement skipped)" if args.skip_enforcement else ""))
    print()

    results: list[tuple[str, bool, str]] = []
    all_passed = True
    for index, (tool, tool_args, expected) in enumerate(gates, start=1):
        label = tool if not tool_args else f"{tool} {' '.join(tool_args)}"
        result = run_gate(tool, tool_args)
        output = (result.stdout or "") + (result.stderr or "")
        missing = [needle for needle in expected if needle not in output]
        ok = result.returncode == 0 and not missing
        state = "PASS" if ok else "FAIL"
        if not ok:
            all_passed = False
        reason = ""
        if result.returncode != 0:
            reason = f"exit {result.returncode}"
        if missing:
            reason = (reason + "; " if reason else "") + \
                f"missing expected output: {missing}"
        print(f"  {state}  {index}. {label}"
              + (f"  ({reason})" if reason else ""))
        results.append((label, ok, output))

    print()
    print("Summary")
    print("-------")
    for index, (label, ok, _) in enumerate(results, start=1):
        print(f"  {'PASS' if ok else 'FAIL'}  {index}. {label}")
    print()
    if all_passed:
        print(f"RESULT: PASS ({len(results)}/{len(results)} gates passed)")
        return 0
    print(f"RESULT: FAIL ({sum(1 for _, ok, _ in results if not ok)} gate(s) failed)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
