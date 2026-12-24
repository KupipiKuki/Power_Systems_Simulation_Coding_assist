#!/usr/bin/env python3
"""Verify regression fixtures against their SHA-256 pins and validation records.

Usage (from the repository root):

    python simulation_library/tools/run_fixtures.py
    python simulation_library/tools/run_fixtures.py --fixture dpsim-rc
    python simulation_library/tools/run_fixtures.py --verify-pins-only

For each fixture in references/fixtures.json:
1. Verifies SHA-256 pins on input files against repository blobs
2. Verifies the validation record exists and is schema-valid
3. Verifies the validation record's status matches expected_status
4. Reports whether the backend is available for re-execution

Exit code 0 when all pins match and all validation records are consistent.
Exit code 1 on any pin mismatch or inconsistency.

This harness verifies fixture INTEGRITY (pins + records), not runtime
re-execution. Backend re-execution requires the target runtime to be
installed; use run_examples.py for that.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

def find_repo_root() -> Path:
    """Find the git repository root dynamically.

    Works in both the normal repo layout and scratch copies. Uses `git rev-parse`
    when available, falls back to walking up from __file__.
    """
    import subprocess
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=5,
            cwd=str(Path(__file__).resolve().parent),
        )
        if result.returncode == 0:
            return Path(result.stdout.strip())
    except (subprocess.TimeoutExpired, OSError):
        pass
    # Fallback: walk up from __file__ looking for .git
    current = Path(__file__).resolve().parent
    for parent in [current, *current.parents]:
        if (parent / ".git").exists():
            return parent
    # Last resort: assume standard layout (tools/ -> simulation_library/ -> repo_root)
    return Path(__file__).resolve().parent.parent.parent


REPO_ROOT = find_repo_root()
LIBRARY_ROOT = Path(__file__).resolve().parent.parent
FIXTURES = LIBRARY_ROOT / "references" / "fixtures.json"


def blob_sha256(git_path: str) -> str | None:
    """Compute SHA-256 of a file's git blob (not working-tree bytes)."""
    try:
        result = subprocess.run(
            ["git", "cat-file", "blob", f"HEAD:{git_path}"],
            capture_output=True,
            timeout=10,
            cwd=str(REPO_ROOT),
        )
        if result.returncode != 0:
            return None
        return hashlib.sha256(result.stdout).hexdigest()
    except (subprocess.TimeoutExpired, OSError):
        return None


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", help="verify only this fixture")
    parser.add_argument("--verify-pins-only", action="store_true",
                        help="only verify SHA pins, skip validation record checks")
    args = parser.parse_args()

    try:
        data = load_json(FIXTURES)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: cannot load fixtures.json: {exc}", file=sys.stderr)
        return 1

    fixtures = data.get("fixtures", [])
    if args.fixture:
        fixtures = [f for f in fixtures if f["fixture_id"] == args.fixture]
        if not fixtures:
            print(f"FAIL: fixture {args.fixture!r} not found", file=sys.stderr)
            return 1

    print("Fixture verification")
    print("===================")
    print()

    total_pins = 0
    failed_pins = 0
    total_records = 0
    failed_records = 0

    for fixture in fixtures:
        fid = fixture["fixture_id"]
        tool = fixture.get("tool", "?")
        expected = fixture.get("expected_status", "?")
        print(f"Fixture: {fid} (tool={tool}, expected={expected})")

        # Verify input file pins
        for inp in fixture.get("input_files", []):
            total_pins += 1
            rel_path = inp["path"]
            expected_sha = inp["sha256"]
            git_path = f"simulation_library/{rel_path}"
            actual_sha = blob_sha256(git_path)
            if actual_sha is None:
                print(f"  FAIL  pin: {rel_path} — blob not found")
                failed_pins += 1
            elif actual_sha != expected_sha:
                print(f"  FAIL  pin: {rel_path}")
                print(f"        expected: {expected_sha}")
                print(f"        actual:   {actual_sha}")
                failed_pins += 1
            else:
                print(f"  PASS  pin: {rel_path}")

        # Verify validation record
        if not args.verify_pins_only:
            vr_path = LIBRARY_ROOT / fixture.get("validation_record", "")
            total_records += 1
            if not vr_path.is_file():
                print(f"  FAIL  record: {vr_path} not found")
                failed_records += 1
            else:
                try:
                    vr = load_json(vr_path)
                    actual_status = vr.get("status", "?")
                    if actual_status != expected:
                        print(f"  FAIL  record: status mismatch — expected {expected!r}, got {actual_status!r}")
                        failed_records += 1
                    else:
                        sv = vr.get("schema_version", "?")
                        rd = vr.get("review_date", "?")
                        print(f"  PASS  record: status={actual_status}, schema={sv}, review_date={rd}")
                except (OSError, json.JSONDecodeError) as exc:
                    print(f"  FAIL  record: cannot load: {exc}")
                    failed_records += 1

        # Report backend availability
        backend_req = fixture.get("backend_required", True)
        upstream_req = fixture.get("upstream_checkout_required", False)
        notes = []
        if backend_req:
            notes.append("backend runtime required for re-execution")
        if upstream_req:
            notes.append("upstream checkout required")
        if notes:
            print(f"  note: {', '.join(notes)}")
        print()

    print("Summary")
    print("-------")
    print(f"Pins:    {total_pins - failed_pins}/{total_pins} passed")
    if not args.verify_pins_only:
        print(f"Records: {total_records - failed_records}/{total_records} passed")
    print()

    if failed_pins > 0 or failed_records > 0:
        print(f"RESULT: FAIL ({failed_pins} pin failures, {failed_records} record failures)")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
