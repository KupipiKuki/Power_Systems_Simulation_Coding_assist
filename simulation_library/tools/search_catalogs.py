#!/usr/bin/env python3
"""Search records and source inventory; matching records retain all citations.

Usage (from the repository root):

    python simulation_library/tools/search_catalogs.py <query>
    python simulation_library/tools/search_catalogs.py <query> --tool dpsim
    python simulation_library/tools/search_catalogs.py --check
    python simulation_library/tools/search_catalogs.py --stats

Modes:
  Search (default): full-text search over records and sources with filters.
  --check:          re-derive counts and verify referential integrity.
                    Exits 1 with named errors on any inconsistency.
  --stats:          print corpus statistics without searching.

The --check mode addresses D-20: without it, catalog drift (stale counts,
dangling source references, tool mapping inconsistencies) is invisible
until a reviewer notices. The TOOL_SOURCES mapping is verified against
actual data rather than trusted.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Maps tool name to the set of source IDs considered primary for that tool.
# --check verifies this mapping against actual data (D-20).
TOOL_SOURCES = {
    "matlab": {"matlab-docs"},
    "simulink": {"simulink-docs"},
    "simscape-electrical": {"simscape-electrical-docs", "simscape-migration"},
    "dpsim": {"dpsim-docs", "dpsim-source"},
    "paraemt": {"paraemt-source"},
    "pyspice": {"pyspice-docs", "pyspice-source"},
    "meep": {"meep-docs"},
    "openems": {"openems-docs"},
    "mufem": {"mufem-docs", "mufem-source"},
}


def load(name: str):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


def cmd_check() -> int:
    """Re-derive counts and verify referential integrity. Exits 1 on errors."""
    errors: list[str] = []

    try:
        sources_doc = load("references/sources.json")
        records_doc = load("catalogs/records.json")
    except (OSError, json.JSONDecodeError) as exc:
        print(f"CHECK FAIL: cannot load data: {exc}", file=sys.stderr)
        return 1

    sources = sources_doc.get("sources", [])
    records = records_doc.get("records", [])
    source_ids = {s["id"] for s in sources}
    record_ids = [r["id"] for r in records]

    # 1. Duplicate ID detection
    for label, ids in (("source", [s["id"] for s in sources]), ("record", record_ids)):
        duplicates = [i for i, count in Counter(ids).items() if count > 1]
        for dup in duplicates:
            errors.append(f"duplicate {label} id: {dup}")

    # 2. Referential integrity: every record's source_ids must resolve
    for record in records:
        for sid in record.get("source_ids", []):
            if sid not in source_ids:
                errors.append(f"record {record['id']!r} references unknown source {sid!r}")

    # 3. TOOL_SOURCES mapping consistency
    record_tools = {r.get("tool", "") for r in records}
    for tool in record_tools:
        if tool and tool not in TOOL_SOURCES:
            errors.append(f"record tool {tool!r} not in TOOL_SOURCES mapping")
    for tool, expected_sources in TOOL_SOURCES.items():
        for sid in expected_sources:
            if sid not in source_ids:
                errors.append(f"TOOL_SOURCES[{tool!r}] references unknown source {sid!r}")
        # Check that at least one record uses this tool (warn, not error)
        if tool not in record_tools:
            print(f"  note: TOOL_SOURCES has {tool!r} but no records use it", file=sys.stderr)

    # 4. Observed-working records must have validation_run
    for record in records:
        if record.get("evidence") == "Observed-working":
            vr = record.get("validation_run")
            if not vr:
                errors.append(f"record {record['id']!r} is Observed-working but has no validation_run")
            elif not (ROOT / vr).is_file():
                errors.append(f"record {record['id']!r} validation_run {vr!r} does not exist")

    # 5. verified-runtime records must have Observed-working + validation_run
    for record in records:
        if record.get("status") == "verified-runtime":
            if record.get("evidence") != "Observed-working":
                errors.append(f"record {record['id']!r} is verified-runtime but evidence is {record.get('evidence')!r}")
            if not record.get("validation_run"):
                errors.append(f"record {record['id']!r} is verified-runtime but has no validation_run")

    # 6. Report derived counts
    status_counts = Counter(r.get("status", "?") for r in records)
    evidence_counts = Counter(r.get("evidence", "?") for r in records)
    tool_counts = Counter(r.get("tool", "?") for r in records)

    print("Catalog check")
    print("=============")
    print(f"Sources: {len(sources)}")
    print(f"Records: {len(records)}")
    print(f"  by status:   {dict(status_counts)}")
    print(f"  by evidence: {dict(evidence_counts)}")
    print(f"  by tool:     {dict(tool_counts)}")
    print()

    if errors:
        print(f"CHECK FAIL: {len(errors)} error(s)", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        return 1

    print("CHECK PASS: all integrity checks passed")
    return 0


def cmd_stats() -> int:
    """Print corpus statistics."""
    sources = load("references/sources.json").get("sources", [])
    records = load("catalogs/records.json").get("records", [])

    print("Corpus statistics")
    print("=================")
    print(f"Sources: {len(sources)}")
    print(f"Records: {len(records)}")
    print()

    by_tool = Counter(r.get("tool", "?") for r in records)
    by_type = Counter(r.get("record_type", "?") for r in records)
    by_status = Counter(r.get("status", "?") for r in records)
    by_evidence = Counter(r.get("evidence", "?") for r in records)

    print("Records by tool:")
    for tool, count in sorted(by_tool.items()):
        print(f"  {tool:25s} {count}")
    print()
    print("Records by type:")
    for rtype, count in sorted(by_type.items()):
        print(f"  {rtype:25s} {count}")
    print()
    print("Records by status:")
    for status, count in sorted(by_status.items()):
        print(f"  {status:25s} {count}")
    print()
    print("Records by evidence:")
    for evidence, count in sorted(by_evidence.items()):
        print(f"  {evidence:25s} {count}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    """Search records and sources (original functionality)."""
    sources = load("references/sources.json")["sources"]
    records = load("catalogs/records.json")["records"]
    tool = args.tool.lower() if args.tool else None
    if tool and tool not in TOOL_SOURCES:
        print(f"unknown tool: {args.tool}", file=sys.stderr)
        return 2

    def search_match(blob: str) -> bool:
        return all(term in blob for term in (args.query or "").lower().split())

    tool_source_ids = set(TOOL_SOURCES[tool]) if tool else set()
    if tool:
        for record in records:
            if record.get("tool", "").casefold() == tool:
                tool_source_ids.update(record.get("source_ids", []))

    def source_match(s: dict) -> bool:
        if tool and s.get("id") not in tool_source_ids:
            return False
        if args.version and args.version.casefold() not in s.get("version_scope", "").casefold():
            return False
        if args.evidence and args.evidence != s.get("evidence"):
            return False
        if args.record_type and args.record_type not in s.get("topics", []):
            return False
        return search_match(json.dumps(s, ensure_ascii=False).casefold())

    def record_match(r: dict) -> bool:
        if tool and r.get("tool", "").casefold() != tool:
            return False
        if args.version and args.version.casefold() not in r.get("version_scope", "").casefold():
            return False
        if args.evidence and r.get("evidence") != args.evidence:
            return False
        if args.record_type and r.get("record_type") != args.record_type:
            return False
        return search_match(json.dumps(r, ensure_ascii=False).casefold())

    records_out = [r for r in records if record_match(r)]
    cited = {sid for r in records_out for sid in r.get("source_ids", [])}
    sources_out = [s for s in sources if s["id"] in cited]

    if args.sources or args.query or any((tool, args.version, args.record_type, args.evidence)):
        direct = [s for s in sources if source_match(s)]
        known = {s["id"] for s in sources_out}
        sources_out += [s for s in direct if s["id"] not in known]

    result = {"records": records_out, "sources": sources_out}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if records_out or sources_out else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Search records and source inventory; matching records retain all citations"
    )
    parser.add_argument("query", nargs="?", help="search query")
    parser.add_argument("--tool", help="filter by tool")
    parser.add_argument("--version", help="filter by version scope")
    parser.add_argument("--type", dest="record_type", help="filter by record type")
    parser.add_argument("--evidence", help="filter by evidence level")
    parser.add_argument("--sources", action="store_true",
                        help="include all sources matching filters when no query is given")
    parser.add_argument("--check", action="store_true",
                        help="re-derive counts and verify referential integrity (D-20)")
    parser.add_argument("--stats", action="store_true", help="print corpus statistics")
    args = parser.parse_args()

    if args.check:
        return cmd_check()
    if args.stats:
        return cmd_stats()

    try:
        return cmd_search(args)
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"catalog search failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
