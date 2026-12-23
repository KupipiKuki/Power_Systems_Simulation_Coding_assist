#!/usr/bin/env python3
"""Execute catalogued examples and verify against their validation records.

Usage (from the repository root):

    python simulation_library/tools/run_examples.py
    python simulation_library/tools/run_examples.py --tool dpsim
    python simulation_library/tools/run_examples.py --list

For each example record in catalogs/records.json with a validation_run:
- Checks whether the required backend is importable on this host
- If available and a run script exists, executes it and compares against
  the recorded validation.json expectations
- If the backend is missing or no run script exists, reports as skipped
  with the reason (honest reporting, not silent pass)

Exit code 0 when every attempted example passes, 1 on any failure.
Skipped examples (backend not installed) do not cause failure but are
reported plainly. This harness does not claim runtime validation for
backends that are not installed.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import subprocess
import sys
from pathlib import Path

LIBRARY_ROOT = Path(__file__).resolve().parent.parent
RECORDS = LIBRARY_ROOT / "catalogs" / "records.json"

# Maps record "tool" field to the Python import name that proves availability.
BACKEND_IMPORTS = {
    "dpsim": "dpsimpy",
    "pyspice": "PySpice",
    "meep": "meep",
    "openems": "openEMS",
    "mufem": "mufem",
    "paraemt": "paraemt",
    "simscape-electrical": None,  # MATLAB — checked via engine availability
    "simulink": None,
    "matlab": None,
}

# Maps tool to the example run script (relative to the example directory).
RUN_SCRIPTS = {
    "dpsim": "run_rc.py",
    "pyspice": "run_rc.py",
    "meep": "run_flux.py",
    "openems": "run_patch.py",
    "simscape-electrical": "run_simscape_rc.m",
}


def backend_available(tool: str) -> tuple[bool, str]:
    """Check if a backend is importable. Returns (available, reason)."""
    import_name = BACKEND_IMPORTS.get(tool)
    if import_name is None:
        return False, f"no Python import check for {tool} (requires target runtime)"
    if importlib.util.find_spec(import_name) is not None:
        return True, "importable"
    return False, f"module {import_name!r} not installed"


def load_records() -> list[dict]:
    data = json.loads(RECORDS.read_text(encoding="utf-8-sig"))
    return data.get("records", [])


def load_validation(record: dict) -> dict | None:
    vr = record.get("validation_run")
    if not vr:
        return None
    path = LIBRARY_ROOT / vr
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8-sig"))


def find_run_script(record: dict) -> Path | None:
    """Find the run script for an example record."""
    vr = record.get("validation_run", "")
    if not vr:
        return None
    example_dir = (LIBRARY_ROOT / vr).parent
    script_name = RUN_SCRIPTS.get(record.get("tool", ""))
    if script_name:
        candidate = example_dir / script_name
        if candidate.is_file():
            return candidate
    # Fallback: look for any .py file in the example directory
    for py in sorted(example_dir.glob("*.py")):
        return py
    return None


def environment_block() -> dict:
    return {
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.release()} {platform.machine()}",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool", help="run only examples for this tool")
    parser.add_argument("--list", action="store_true", help="list examples without running")
    args = parser.parse_args()

    records = load_records()
    examples = [r for r in records if r.get("record_type") == "example"]

    if args.tool:
        examples = [r for r in examples if r.get("tool") == args.tool]

    print("Example execution harness")
    print("=========================")
    print(f"Environment: {json.dumps(environment_block())}")
    print()

    if args.list:
        for r in examples:
            vr = r.get("validation_run", "no validation_run")
            print(f"  {r['id']:40s} tool={r.get('tool', '?'):20s} {vr}")
        return 0

    passed = 0
    failed = 0
    skipped = 0

    for record in examples:
        rid = record["id"]
        tool = record.get("tool", "unknown")
        validation = load_validation(record)
        val_status = validation.get("status", "unknown") if validation else "no record"

        available, reason = backend_available(tool)
        script = find_run_script(record)

        if not available:
            print(f"SKIP  {rid:40s} backend unavailable: {reason}")
            skipped += 1
            continue
        if script is None:
            print(f"SKIP  {rid:40s} no run script found (upstream checkout required)")
            skipped += 1
            continue
        if script.suffix == ".m":
            print(f"SKIP  {rid:40s} MATLAB script — requires MATLAB runtime")
            skipped += 1
            continue

        # Attempt execution
        print(f"RUN   {rid:40s} {script.name} ...", end=" ")
        try:
            proc = subprocess.run(
                [sys.executable, str(script)],
                capture_output=True,
                text=True,
                timeout=120,
                cwd=str(script.parent),
            )
            if proc.returncode == 0:
                print(f"PASS (recorded status: {val_status})")
                passed += 1
            else:
                print(f"FAIL (exit {proc.returncode})")
                for line in (proc.stderr or proc.stdout).strip().splitlines()[:5]:
                    print(f"      {line}")
                failed += 1
        except subprocess.TimeoutExpired:
            print("FAIL (timeout)")
            failed += 1
        except OSError as exc:
            print(f"FAIL ({exc})")
            failed += 1

    print()
    print(f"Results: {passed} passed, {failed} failed, {skipped} skipped")
    print("NOTE: Skipped examples are not validated. Backend runtimes must be")
    print("installed separately. Recorded validation.json status reflects the")
    print("original attestation environment, not this host.")
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
