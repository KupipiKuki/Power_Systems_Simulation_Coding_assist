#!/usr/bin/env python3
"""Automated enforcement tests — proves every checker catches injected defects.

Runs each negative test in a temporary scratch copy. Never modifies the
real repository. Exit 0 only if all enforcement paths fire correctly.

Usage (from the repository root):

    python simulation_library/tools/test_enforcement.py

Coverage (one test per enforcement path):

  test_bad_validation_status    check_package.py rejects an unknown
                                validation.json status (N-04 enum)
  test_dangling_source_ref      check_package.py rejects an unknown
                                source_id in a record (referential integrity)
  test_dangling_alias_source    check_package.py rejects an unknown source_id
                                in symbol_aliases.json (AR2-04)
  test_dangling_index_record    check_package.py rejects an unknown record_id
                                in object_index.json (AR2-04)
  test_dangling_index_fixture   check_package.py rejects an unknown fixture_id
                                in object_index.json (AR2-04)
  test_corrupted_sha_pin        run_fixtures.py rejects a modified fixtures.json
                                SHA-256 pin
  test_search_check_dangling    search_catalogs.py --check rejects an unknown
                                source_id in a record (D-20)
  test_scratch_copy_paths       all tools exit 0 on a clean, renamed scratch
                                copy (R2-05 path independence)

Added in Phase 5 correctness coding pass. Automates QA/QC handoff
checks E1-E3 and architect AR2-04 negative tests.

Note on run_fixtures.py in scratch copies: SHA pins are verified against
git blobs (`git cat-file blob HEAD:...`), so the scratch-copy test
initializes a git repository inside the scratch copy. This is a property
of the fixture design, not a tool defect; the tool's behavior is
unchanged. If git is unavailable, that tool is reported SKIP.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from repo_utils import LIBRARY_ROOT  # noqa: E402


def run_tool(scratch_root: Path, tool_name: str, *args: str) -> subprocess.CompletedProcess:
    """Run a tool from the scratch copy and return the result."""
    tool_path = scratch_root / "simulation_library" / "tools" / tool_name
    return subprocess.run(
        [sys.executable, str(tool_path), *args],
        capture_output=True, text=True,
        cwd=str(scratch_root),
    )


def copy_library(scratch_root: Path) -> Path:
    """Copy simulation_library/ to the scratch root. Returns the copy path."""
    dest = scratch_root / "simulation_library"
    shutil.copytree(LIBRARY_ROOT, dest)
    return dest


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def git_available() -> bool:
    result = subprocess.run(["git", "--version"], capture_output=True, text=True)
    return result.returncode == 0


def git_init_scratch(scratch_root: Path) -> bool:
    """Initialize a git repository inside the scratch copy.

    run_fixtures.py verifies SHA pins against git blobs, so a scratch
    copy needs committed content for its pins to verify. Uses
    core.autocrlf=false so committed blobs equal working-tree bytes,
    which equal the pinned blobs in this repository.
    """
    base = ["git", "-c", "user.name=enforcement-test",
            "-c", "user.email=enforcement-test@example.invalid",
            "-c", "core.autocrlf=false"]
    for args in (["init", "-q"], ["add", "-A", "-f"],
                 ["commit", "-q", "-m", "scratch copy for enforcement test"]):
        result = subprocess.run(base + args, capture_output=True, text=True,
                                cwd=str(scratch_root))
        if result.returncode != 0:
            print(f"    (git {' '.join(args)} failed: "
                  f"{(result.stderr or result.stdout).strip()[:120]})")
            return False
    return True


def make_scratch() -> tuple[Path, Path]:
    """Create a scratch root with a fresh copy of simulation_library/."""
    scratch = Path(tempfile.mkdtemp(prefix="enforcement_"))
    lib = copy_library(scratch)
    return scratch, lib


# ---------------------------------------------------------------------------
# Injection helpers: mutate the scratch copy's JSON, never the real repo.
# ---------------------------------------------------------------------------

def inject_bad_validation_status(lib: Path) -> None:
    path = lib / "examples" / "dpsim_rc" / "validation.json"
    data = load_json(path)
    data["status"] = "probably-fine"
    save_json(path, data)


def inject_dangling_record_source(lib: Path) -> tuple[str, str]:
    path = lib / "catalogs" / "records.json"
    data = load_json(path)
    bogus = "no-such-source-xyz"
    index = next(i for i, r in enumerate(data["records"])
                 if r.get("id") == "dpsim.emt-rc")
    data["records"][index].setdefault("source_ids", []).append(bogus)
    save_json(path, data)
    return f"records[{index}]", bogus


def inject_dangling_alias_source(lib: Path) -> str:
    path = lib / "references" / "symbol_aliases.json"
    data = load_json(path)
    bogus = "no-such-source-abc"
    data["aliases"][0].setdefault("source_ids", []).append(bogus)
    save_json(path, data)
    return bogus


def inject_dangling_index_record(lib: Path) -> str:
    path = lib / "references" / "object_index.json"
    data = load_json(path)
    bogus = "no-such-record-xyz"
    data["objects"][0].setdefault("record_ids", []).append(bogus)
    save_json(path, data)
    return bogus


def inject_dangling_index_fixture(lib: Path) -> str:
    path = lib / "references" / "object_index.json"
    data = load_json(path)
    bogus = "no-such-fixture"
    data["objects"][0]["fixture_id"] = bogus
    save_json(path, data)
    return bogus


def corrupt_first_sha_pin(lib: Path) -> str:
    path = lib / "references" / "fixtures.json"
    data = load_json(path)
    pin = data["fixtures"][0]["input_files"][0]
    flipped = "b" if pin["sha256"][0] != "b" else "a"
    pin["sha256"] = flipped + pin["sha256"][1:]
    save_json(path, data)
    return pin["path"]


# ---------------------------------------------------------------------------
# Tests: each returns (passed, detail).
# ---------------------------------------------------------------------------

def test_bad_validation_status() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="enforcement_") as tmp:
        scratch = Path(tmp)
        copy_library(scratch)
        inject_bad_validation_status(scratch / "simulation_library")
        result = run_tool(scratch, "check_package.py")
        output = (result.stdout or "") + (result.stderr or "")
        ok = (result.returncode == 1
              and "probably-fine" in output
              and "outside enum" in output
              and "dpsim_rc" in output)
        return ok, f"exit={result.returncode}"


def test_dangling_source_ref() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="enforcement_") as tmp:
        scratch = Path(tmp)
        copy_library(scratch)
        label, bogus = inject_dangling_record_source(scratch / "simulation_library")
        result = run_tool(scratch, "check_package.py")
        output = (result.stdout or "") + (result.stderr or "")
        ok = (result.returncode == 1
              and f"{label} references unknown source {bogus}" in output)
        return ok, f"exit={result.returncode}"


def test_dangling_alias_source() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="enforcement_") as tmp:
        scratch = Path(tmp)
        copy_library(scratch)
        bogus = inject_dangling_alias_source(scratch / "simulation_library")
        result = run_tool(scratch, "check_package.py")
        output = (result.stdout or "") + (result.stderr or "")
        ok = (result.returncode == 1
              and f"references unknown source {bogus}" in output
              and "symbol_aliases[" in output)
        return ok, f"exit={result.returncode}"


def test_dangling_index_record() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="enforcement_") as tmp:
        scratch = Path(tmp)
        copy_library(scratch)
        bogus = inject_dangling_index_record(scratch / "simulation_library")
        result = run_tool(scratch, "check_package.py")
        output = (result.stdout or "") + (result.stderr or "")
        ok = (result.returncode == 1
              and f"references unknown record {bogus}" in output
              and "object_index[" in output)
        return ok, f"exit={result.returncode}"


def test_dangling_index_fixture() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="enforcement_") as tmp:
        scratch = Path(tmp)
        copy_library(scratch)
        bogus = inject_dangling_index_fixture(scratch / "simulation_library")
        result = run_tool(scratch, "check_package.py")
        output = (result.stdout or "") + (result.stderr or "")
        ok = (result.returncode == 1
              and f"references unknown fixture {bogus}" in output)
        return ok, f"exit={result.returncode}"


def test_corrupted_sha_pin() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="enforcement_") as tmp:
        scratch = Path(tmp)
        copy_library(scratch)
        pinned_path = corrupt_first_sha_pin(scratch / "simulation_library")
        result = run_tool(scratch, "run_fixtures.py", "--verify-pins-only")
        output = (result.stdout or "") + (result.stderr or "")
        ok = (result.returncode == 1
              and "RESULT: FAIL" in output
              and pinned_path in output
              and "FAIL  pin:" in output)
        return ok, f"exit={result.returncode}"


def test_search_check_dangling() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="enforcement_") as tmp:
        scratch = Path(tmp)
        copy_library(scratch)
        label, bogus = inject_dangling_record_source(scratch / "simulation_library")
        result = run_tool(scratch, "search_catalogs.py", "--check")
        output = (result.stdout or "") + (result.stderr or "")
        ok = (result.returncode == 1
              and "CHECK FAIL" in output
              and f"references unknown source {bogus!r}" in output)
        return ok, f"exit={result.returncode}"


def test_scratch_copy_paths() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory(prefix="enforcement_scratch_") as tmp:
        scratch = Path(tmp)
        copy_library(scratch)
        # The scratch ROOT directory name is unique per run (tempfile), and
        # the tools are invoked with cwd inside it — proving path
        # independence from the real repository location (R2-05).
        # run_fixtures.py verifies pins against `HEAD:simulation_library/...`
        # blobs, so the scratch copy needs a git repository containing the
        # library at its standard inner path.
        git_ok = git_available() and git_init_scratch(scratch)
        tools_path = scratch / "simulation_library" / "tools"
        commands = [
            ("check_package.py", []),
            ("search_catalogs.py", ["--check"]),
            ("validate_catalogs.py", []),
            ("run_examples.py", []),
            ("compare_interfaces.py", ["--list"]),
            ("run_fixtures.py", []),
        ]
        for tool_name, args in commands:
            if tool_name == "run_fixtures.py" and not git_ok:
                print("    SKIP run_fixtures.py (git unavailable in scratch copy)")
                continue
            result = subprocess.run(
                [sys.executable, str(tools_path / tool_name), *args],
                capture_output=True, text=True, cwd=str(scratch),
            )
            if result.returncode != 0:
                detail = (result.stdout or "") + (result.stderr or "")
                return False, f"{tool_name} exit={result.returncode}: {detail[-300:]}"
        return True, "all tools exit 0 from scratch copy at unique temp path"


TESTS = [
    ("test_bad_validation_status", test_bad_validation_status),
    ("test_dangling_source_ref", test_dangling_source_ref),
    ("test_dangling_alias_source", test_dangling_alias_source),
    ("test_dangling_index_record", test_dangling_index_record),
    ("test_dangling_index_fixture", test_dangling_index_fixture),
    ("test_corrupted_sha_pin", test_corrupted_sha_pin),
    ("test_search_check_dangling", test_search_check_dangling),
    ("test_scratch_copy_paths", test_scratch_copy_paths),
]


def main() -> int:
    print("Enforcement tests")
    print("=================")
    print()
    passed = 0
    failed = 0
    for name, test in TESTS:
        try:
            ok, detail = test()
        except Exception as exc:  # noqa: BLE001 - report, then fail the run
            ok, detail = False, f"exception: {exc!r}"
        state = "PASS" if ok else "FAIL"
        print(f"  {state}  {name}  ({detail})")
        if ok:
            passed += 1
        else:
            failed += 1
    print()
    print(f"Summary: {passed}/{len(TESTS)} enforcement tests passed")
    if failed:
        print(f"RESULT: FAIL ({failed} test(s) failed)")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
