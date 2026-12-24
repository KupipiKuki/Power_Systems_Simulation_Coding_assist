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
