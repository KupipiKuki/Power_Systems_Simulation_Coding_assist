#!/usr/bin/env python3
"""Validate all catalogs against their JSON Schemas using full Draft 2020-12.

Usage (from the repository root):

    python simulation_library/tools/validate_catalogs.py

Exit code 0 when every pair passes, 1 otherwise.

This validator uses the jsonschema library with Draft202012Validator and
FormatChecker for full specification compliance. It complements
check_package.py (which enforces a documented subset with zero dependencies).
Run both: check_package.py for fast subset enforcement, validate_catalogs.py
for full 2020-12 conformance.

Requires: python -m pip install -r simulation_library/tools/requirements-validation.txt
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator, FormatChecker
except ImportError as exc:
    sys.exit(
        f"Missing validation dependency ({exc}). Install with:\n"
        "  python -m pip install -r simulation_library/tools/requirements-validation.txt"
    )

LIBRARY_ROOT = Path(__file__).resolve().parent.parent

# Schema file -> list of data files to validate against it.
# Validation records are discovered dynamically (one per example directory).
STATIC_PAIRS = {
    "schemas/source.schema.json": ["references/sources.json"],
    "schemas/record.schema.json": ["catalogs/records.json"],
    "schemas/troubleshooting.schema.json": ["references/troubleshooting.json"],
    "schemas/fixtures.schema.json": ["references/fixtures.json"],
    "schemas/object_index.schema.json": ["references/object_index.json"],
    "schemas/symbol_aliases.schema.json": ["references/symbol_aliases.json"],
}


def discover_validation_pairs() -> dict[str, list[str]]:
    """Map validation.schema.json to every examples/*/validation.json."""
    pairs: dict[str, list[str]] = {}
    examples = LIBRARY_ROOT / "examples"
    if examples.is_dir():
        targets = sorted(
            str(p.relative_to(LIBRARY_ROOT))
            for p in examples.glob("*/validation.json")
        )
        if targets:
            pairs["schemas/validation.schema.json"] = targets
    return pairs


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def validate_pair(schema_path: Path, data_path: Path, format_checker: FormatChecker) -> list[str]:
    """Validate one data file against one schema. Returns list of error strings.

    Special case: if the data file is a wrapper object with a "records" array
    (catalogs/records.json), each item in the array is validated individually
    against the record-level schema.
    """
    errors: list[str] = []
    try:
        schema = load_json(schema_path)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"schema load failed: {exc}"]
    try:
        instance = load_json(data_path)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"data load failed: {exc}"]

    validator = Draft202012Validator(schema, format_checker=format_checker)

    # Handle wrapper objects that contain an array of records.
    if isinstance(instance, dict) and isinstance(instance.get("records"), list):
        for i, record in enumerate(instance["records"]):
            for error in sorted(
                validator.iter_errors(record), key=lambda e: list(e.absolute_path)
            ):
                location = "/".join(str(p) for p in error.absolute_path) or "<root>"
                errors.append(f"  records[{i}].{location}: {error.message}")
        return errors

    for error in sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path)):
        location = "/".join(str(p) for p in error.absolute_path) or "<root>"
        errors.append(f"  {location}: {error.message}")
    return errors


def main() -> int:
    format_checker = FormatChecker()
    all_pairs = {**STATIC_PAIRS, **discover_validation_pairs()}

    total_files = 0
    failures = 0

    print("Full JSON Schema Draft 2020-12 validation")
    print("==========================================")
    print()

    for schema_rel, data_rels in sorted(all_pairs.items()):
        schema_path = LIBRARY_ROOT / schema_rel
        if not schema_path.is_file():
            print(f"FAIL  {schema_rel}  (schema file missing)")
            failures += 1
            continue
        for data_rel in data_rels:
            total_files += 1
            data_path = LIBRARY_ROOT / data_rel
            label = f"{data_rel}  vs  {schema_rel}"
            if not data_path.is_file():
                print(f"FAIL  {label}  (data file missing)")
                failures += 1
                continue
            errors = validate_pair(schema_path, data_path, format_checker)
            if errors:
                print(f"FAIL  {label}")
                for e in errors[:10]:
                    print(e)
                if len(errors) > 10:
                    print(f"  ... and {len(errors) - 10} more")
                failures += 1
            else:
                print(f"PASS  {label}")

    print()
    passed = total_files - failures
    print(f"{passed}/{total_files} files passed full Draft 2020-12 validation")
    print("RESULT:", "PASS" if failures == 0 else f"FAIL ({failures} problem(s))")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
