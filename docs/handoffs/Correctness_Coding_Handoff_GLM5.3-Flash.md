# Correctness Coding Handoff — Tool Hardening & Enforcement Automation
## Power_Systems_Simulation_Coding_assist — Phase 5 pre-release correctness coding

---

## 1. Header

- **Coder (name/handle):** GLM5.3-Flash on Opencode
- **Model (loaded) — REQUIRED:** [Fill in from your session header — exact model name/ID. Owner-attested; not verifiable by reviewer.]
- **Date:** [YYYY-MM-DD]
- **Repo:** `Power_Systems_Simulation_Coding_assist`
- **Branch:** `codex/power-systems-simulation-0.1.0`
- **Base commit:** `69701ab` (Round 2 Low/Info fixes — all findings remediated except R2-11 governance)
- **Issued by:** Mistral Vibe (coder, Round 2 remediation)
- **Prior reviews:**
  - QA/QC Round 1 (DeepSeek): `docs/handoffs/QA_QC_Round1_Report.md` — FAIL on release claim
  - QA/QC Round 2 (Mistral Vibe): `docs/handoffs/QA_QC_Round2_Report.md` — PASS WITH FINDINGS
  - Architect Round 1 (Qwen3.8-Flash): `docs/audits/round1_architect_audit.md` — PASS WITH FINDINGS
  - Architect Round 2 (Qwen3.8-Flash): `docs/audits/round2_architect_audit.md` — PASS WITH FINDINGS

---

## 2. Purpose

All Round 2 findings (R2-01…R2-13, AR2-01…AR2-09) are remediated and committed. The repository is technically sound — every gate command reproduces from any host. This handoff assigns **correctness coding** work that hardens the tool layer against the defect classes that Round 1 and Round 2 exposed, and automates the enforcement proof that is currently manual.

This is **new code**, not remediation. No data, schema, catalog, or documentation changes are authorized.

---

## 3. Background: defect classes this coding pass prevents

| Class | Round 1 / Round 2 instance | Root cause | This handoff's fix |
|-------|---------------------------|------------|-------------------|
| Path resolution drift | R2-05: `run_fixtures.py` hard-coded `parents[2]` | Each tool resolves paths differently | Shared `repo_utils.py` module (§4.1) |
| Manual enforcement proof | E1–E3 negative tests require manual scratch-copy steps | No automated test suite | `test_enforcement.py` (§4.2) |
| Gate fragmentation | QA report: "7 commands, ~5 s" to verify | No single entry point | `verify_all.py` (§4.3) |
| No pre-commit safety net | D-30: no CI/CD or hooks (Phase 5.7, optional) | Not yet implemented | `.pre-commit-config.yaml` (§4.4) |

---

## 4. Coding tasks

### 4.1 — Shared path resolution module: `simulation_library/tools/repo_utils.py`

**Problem:** Six tools use three different path resolution patterns:
- `check_package.py:7` — `ROOT=pathlib.Path(__file__).resolve().parents[1]`
- `search_catalogs.py:30` — `ROOT = pathlib.Path(__file__).resolve().parents[1]`
- `validate_catalogs.py:32` — `LIBRARY_ROOT = Path(__file__).resolve().parent.parent`
- `run_examples.py:32` — `LIBRARY_ROOT = Path(__file__).resolve().parent.parent`
- `compare_interfaces.py:30` — `LIBRARY_ROOT = Path(__file__).resolve().parent.parent`
- `run_fixtures.py:58-59` — `find_repo_root()` + `LIBRARY_ROOT = Path(__file__).resolve().parent.parent`

All resolve to the same effective directory today, but the syntactic divergence is how R2-05 happened (`parents[2]` vs `parent.parent`). A shared module makes the correct pattern the only pattern.

**Create `simulation_library/tools/repo_utils.py`:**

```python
"""Shared path resolution for all simulation_library tools.

Single source of truth for repository and library root discovery.
All tools import from here — no tool defines its own path logic.

Added in Phase 5 correctness coding pass. Prevents the R2-05 defect
class (path resolution drift across tools).
"""
from __future__ import annotations

import subprocess
from pathlib import Path


def find_repo_root() -> Path:
    """Find the git repository root dynamically.

    Works in both the normal repo layout and scratch copies. Uses
    `git rev-parse` when available, falls back to walking up from
    __file__. This is the function that was inlined in run_fixtures.py
    during R2-05 remediation; it is now shared by all tools.
    """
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
    current = Path(__file__).resolve().parent
    for parent in [current, *current.parents]:
        if (parent / ".git").exists():
            return parent
    return Path(__file__).resolve().parent.parent.parent


def find_library_root() -> Path:
    """Find the simulation_library/ directory containing this tool.

    Resolves from __file__ regardless of the repository root name,
    so scratch copies at any path work correctly.
    """
    return Path(__file__).resolve().parent.parent


REPO_ROOT = find_repo_root()
LIBRARY_ROOT = find_library_root()
```

**Then update all six tools** to import from `repo_utils` instead of defining their own path logic:

| Tool | Current line | Replace with |
|------|-------------|--------------|
| `check_package.py:7` | `ROOT=pathlib.Path(__file__).resolve().parents[1]` | `from repo_utils import LIBRARY_ROOT as ROOT` |
| `search_catalogs.py:30` | `ROOT = pathlib.Path(__file__).resolve().parents[1]` | `from repo_utils import LIBRARY_ROOT as ROOT` |
| `validate_catalogs.py:32` | `LIBRARY_ROOT = Path(__file__).resolve().parent.parent` | `from repo_utils import LIBRARY_ROOT` |
| `run_examples.py:32` | `LIBRARY_ROOT = Path(__file__).resolve().parent.parent` | `from repo_utils import LIBRARY_ROOT` |
| `compare_interfaces.py:30` | `LIBRARY_ROOT = Path(__file__).resolve().parent.parent` | `from repo_utils import LIBRARY_ROOT` |
| `run_fixtures.py:33-60` | Inline `find_repo_root()` + `LIBRARY_ROOT` | `from repo_utils import REPO_ROOT, LIBRARY_ROOT` |

**Constraint:** The import must work when the tool is run as `python simulation_library/tools/<tool>.py` from the repo root. Since `repo_utils.py` sits beside the tools, a bare `from repo_utils import ...` works because Python adds the script's directory to `sys.path`. Verify this works for all six tools after editing.

---

### 4.2 — Automated enforcement test suite: `simulation_library/tools/test_enforcement.py`

**Problem:** The QA/QC Round 2 handoff (§5, checks E1–E3) describes negative tests that must be "run in scratch copy — do NOT modify the repo." These are manual, error-prone, and easy to skip. The architect's AR2-04 negative test (poisoned `symbol_aliases.source_ids` and `object_index.record_ids`) is also manual. Enforcement is only real if it is continuously proven.

**Create `simulation_library/tools/test_enforcement.py`** — a zero-dependency test runner that automates every negative test in a temporary scratch copy, proves each checker catches injected defects, and exits 0 only if all enforcement paths fire correctly.

The suite must cover at minimum:

| Test | Injects | Expects | Proves |
|------|---------|---------|--------|
| `test_bad_validation_status` | `status: "probably-fine"` in a `validation.json` | `check_package.py` exit 1, names the file and enum | N-04 enum enforcement |
| `test_dangling_source_ref` | Unknown `source_id` in a record | `check_package.py` exit 1 | Referential integrity (records) |
| `test_dangling_alias_source` | Unknown `source_id` in `symbol_aliases.json` | `check_package.py` exit 1 | AR2-04 enforcement (aliases) |
| `test_dangling_index_record` | Unknown `record_id` in `object_index.json` | `check_package.py` exit 1 | AR2-04 enforcement (object index) |
| `test_dangling_index_fixture` | Unknown `fixture_id` in `object_index.json` | `check_package.py` exit 1 | AR2-04 enforcement (fixtures) |
| `test_corrupted_sha_pin` | Modified blob SHA in `fixtures.json` | `run_fixtures.py` exit 1 | Fixture pin enforcement |
| `test_search_check_dangling` | Unknown `source_id` in a record | `search_catalogs.py --check` exit 1 | D-20 enforcement |
| `test_scratch_copy_paths` | Run all tools from a renamed scratch copy | All tools exit 0 on clean copy | R2-05 fix (path independence) |

**Design requirements:**
- Use `tempfile.TemporaryDirectory()` for scratch copies — never touch the real repo
- Copy the entire `simulation_library/` tree to the scratch directory
- Inject defects by loading JSON, modifying, writing back
- Run the tool via `subprocess.run([sys.executable, str(scratch_tool_path)])`
- Capture stdout/stderr and assert on exit code + error message content
- Print a summary: `PASS`/`FAIL` per test, overall exit 0 only if all pass
- Zero third-party dependencies (stdlib only: `tempfile`, `shutil`, `subprocess`, `json`, `sys`, `pathlib`)

**Reference pattern** (the scratch-copy technique is already proven in `run_fixtures.py`'s `find_repo_root()` fallback):

```python
#!/usr/bin/env python3
"""Automated enforcement tests — proves every checker catches injected defects.

Runs each negative test in a temporary scratch copy. Never modifies the
real repository. Exit 0 only if all enforcement paths fire correctly.

Usage (from the repository root):
    python simulation_library/tools/test_enforcement.py

Added in Phase 5 correctness coding pass. Automates QA/QC handoff
checks E1-E3 and architect AR2-04 negative tests.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LIBRARY_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = Path(__file__).resolve().parent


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


# ... test functions follow, each returning (name, passed, detail) ...
```

---

### 4.3 — Unified gate script: `simulation_library/tools/verify_all.py`

**Problem:** The QA/QC Round 2 report states verification requires "7 commands, ~5 s." A single entry point reduces the chance of a reviewer running a subset and missing a failure.

**Create `simulation_library/tools/verify_all.py`** — runs all gate commands in sequence, reports per-command pass/fail, and exits 0 only if every command passes.

```
Usage (from the repository root):
    python simulation_library/tools/verify_all.py
    python simulation_library/tools/verify_all.py --skip-enforcement   # fast mode, skips test_enforcement.py
```

**Commands to run (in order):**

| # | Command | Expected |
|---|---------|----------|
| 1 | `check_package.py` | exit 0, "Package check passed: 38 sources, 11 records" |
| 2 | `validate_catalogs.py` | exit 0, "13/13 files passed" |
| 3 | `search_catalogs.py --check` | exit 0, "CHECK PASS" |
| 4 | `run_fixtures.py` | exit 0, "Pins: 9/9 passed, Records: 7/7 passed" |
| 5 | `run_examples.py` | exit 0, 7 skipped (no backends) |
| 6 | `compare_interfaces.py --list` | exit 0, lists 2 cases |
| 7 | `test_enforcement.py` | exit 0, all enforcement tests pass |

Print a summary table at the end. Exit 0 only if all 7 pass.

---

### 4.4 — Pre-commit hooks: `.pre-commit-config.yaml`

**Problem:** Phase 5.7 (D-30) lists CI/CD or pre-commit hooks as optional. The reference repo has none either (benchmark parity), but a pre-commit hook catches data-layer regressions before they are committed, which is exactly the R2-01/R2-02/R2-03 defect class (docs drift from data).

**Create `.pre-commit-config.yaml`** at the repository root:

```yaml
# Pre-commit hooks for Power_Systems_Simulation_Coding_assist
# Added in Phase 5 correctness coding pass (D-30 / Phase 5.7).
# Install: pip install pre-commit && pre-commit install

repos:
  - repo: local
    hooks:
      - id: check-package
        name: Package subset checker
        entry: python simulation_library/tools/check_package.py
        language: system
        files: ^simulation_library/.*\.(json|py)$
        pass_filenames: false

      - id: search-check
        name: Catalog integrity check
        entry: python simulation_library/tools/search_catalogs.py --check
        language: system
        files: ^simulation_library/.*\.json$
        pass_filenames: false

      - id: validate-catalogs
        name: Full JSON Schema 2020-12 validation
        entry: python simulation_library/tools/validate_catalogs.py
        language: system
        files: ^simulation_library/.*\.(json|schema\.json)$
        pass_filenames: false

      - id: verify-fixtures
        name: Fixture pin verification
        entry: python simulation_library/tools/run_fixtures.py --verify-pins-only
        language: system
        files: ^simulation_library/(references/fixtures\.json|examples/.*)$
        pass_filenames: false
```

**Note:** `validate_catalogs.py` requires `jsonschema` (see `requirements-validation.txt`). The pre-commit hook will fail with a clear error if `jsonschema` is not installed — that is correct behavior, not a bug. Document this in the commit message.

---

## 5. Do not

- **Do not** modify any file under `simulation_library/schemas/`, `simulation_library/references/`, `simulation_library/catalogs/`, or `simulation_library/examples/` — the data layer is verified and frozen at `69701ab`.
- **Do not** modify `docs/implementation_plan.md`, `docs/release/README.md`, `CHANGELOG.md`, `simulation_library/manifest.json`, or any file under `docs/handoffs/` or `docs/audits/` — R2-11 (governance) is a pending owner decision, not a coding task.
- **Do not** change the behavior of any existing tool — only the path resolution internals change in §4.1. All exit codes, output messages, and enforcement logic must remain identical.
- **Do not** add third-party dependencies to any new file — everything must be stdlib-only except where `validate_catalogs.py` already requires `jsonschema`.
- **Do not** create a git tag, merge to `main`, or modify `manifest.json` status. Release acceptance is the owner's prerogative.
- **Do not** re-run backend runtimes. DPsim, ParaEMT, PySpice/ngspice, Meep, openEMS, mufem, and MATLAB are not installed on this host.

---

## 6. Verification before you report back

Run from the repository root. All commands must pass (exit 0).

```bash
# === A. Existing gates still pass (no regression from §4.1 path changes) ===

python simulation_library/tools/check_package.py
# Expected: "Package check passed: 38 sources, 11 records." exit 0

python simulation_library/tools/validate_catalogs.py
# Expected: "13/13 files passed" exit 0

python simulation_library/tools/search_catalogs.py --check
# Expected: "CHECK PASS: all integrity checks passed" exit 0

python simulation_library/tools/run_fixtures.py
# Expected: "Pins: 9/9 passed, Records: 7/7 passed" exit 0

python simulation_library/tools/run_examples.py
# Expected: 7 skipped, exit 0

python simulation_library/tools/compare_interfaces.py --list
# Expected: Lists 2 comparison cases, exit 0

# === B. New code works ===

# B1. repo_utils.py imports cleanly from all six tools
python -c "
import sys; sys.path.insert(0, 'simulation_library/tools')
from repo_utils import REPO_ROOT, LIBRARY_ROOT
print(f'REPO_ROOT={REPO_ROOT}')
print(f'LIBRARY_ROOT={LIBRARY_ROOT}')
assert LIBRARY_ROOT.name == 'simulation_library', 'LIBRARY_ROOT must be simulation_library/'
print('repo_utils OK')"

# B2. test_enforcement.py — all negative tests pass
python simulation_library/tools/test_enforcement.py
# Expected: all tests PASS, exit 0

# B3. verify_all.py — unified gate passes
python simulation_library/tools/verify_all.py
# Expected: 7/7 commands pass, exit 0

# B4. Scratch-copy independence (R2-05 regression proof)
# Copy the repo to a differently-named directory and run all tools
mkdir -p /tmp/scratch_renamed && cp -r simulation_library /tmp/scratch_renamed/sl_copy
cd /tmp/scratch_renamed/sl_copy/tools
python check_package.py && python search_catalogs.py --check && python run_fixtures.py
# Expected: all exit 0 (proves path independence)

# === C. Pre-commit config is valid YAML ===

python -c "import yaml; yaml.safe_load(open('.pre-commit-config.yaml'))" 2>&1 || \
  python -c "
# Fallback: basic YAML syntax check without pyyaml
import re
content = open('.pre-commit-config.yaml').read()
assert 'repos:' in content, 'missing repos key'
assert 'check-package' in content, 'missing check-package hook'
print('pre-commit config syntax OK (basic check)')"
```

---

## 7. Report template

Return findings as `docs/handoffs/Correctness_Coding_Report_GLM5.3-Flash.md`:

```
Coder (name/handle):
Model (loaded) — REQUIRED: exact model name/ID, owner-attested.
Date:
Base commit:
Commits created:

§4.1 repo_utils.py — created, all 6 tools updated, import verified:
§4.2 test_enforcement.py — created, N tests, all pass:
§4.3 verify_all.py — created, 7/7 gates pass:
§4.4 .pre-commit-config.yaml — created, syntax valid:

Regression check (Section 6A — all 6 existing gates still pass):
Scratch-copy independence proof (Section 6, B4):

Deviations from handoff (if any):
New defects introduced (if any):

Verdict: COMPLETE / COMPLETE WITH DEVIATIONS / BLOCKED
```

---

**End of handoff.**
