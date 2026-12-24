# Provenance — openEMS patch antenna fixture

## Upstream source
- **Repository:** https://github.com/thliebig/openEMS
- **Release:** v0.37.0 (published 2026-10-09, verified via GitHub API)
- **Tutorial:** `Simple_Patch_Antenna.py` from the official MSVC bundle
- **Tutorial SHA-256:** `0ceb3c94e8f95a54e9aeb70d440507ac5d5d03e7f90cd3f97cdef6b162a116dc`
- **Bundle SHA-256:** `e4f14fd6e9be7d0c1fd9c244768c21c1c2b62b8aa81f08253ebf6e06040cda5a`
- **License:** GPL-3.0 (see upstream repository)

## This fixture
- **File:** `run_patch.py` — wrapper that patches and executes the upstream tutorial
- **Validation record:** `validation.json` (schema v1.1.0, status: `passed`)
- **Attested environment:** CPython 3.14.0, Windows x64 MSVC bundle, openEMS 0.37.0 / CSXCAD 0.7.0
- **Attestation date:** 2026-12-19

## Verification
- Requires the official openEMS 0.37.0 MSVC bundle
- Run: `python run_patch.py --bundle <bundle-dir> --output <fresh-dir>`
- Verifies tutorial SHA-256 before execution
- Compares S11 dip at two mesh resolutions (20 and 26 cells/wavelength)
- Source inventory entries: `openems-037`, `openems-docs`
