# Provenance — Meep vacuum flux fixture

## Upstream source
- **Repository:** https://github.com/NanoComp/meep
- **Documentation:** https://meep.readthedocs.io/
- **License:** GPL-2.0 (see upstream repository)

## This fixture
- **File:** `run_flux.py` — original work using standard Meep API
- **Validation record:** `validation.json` (schema v1.1.0, status: `passed`)
- **Attested environment:** CPython 3.14.4, Ubuntu WSL x86-64, Meep 1.29.0
- **Attestation date:** 2026-12-19

## Known issue
- **Version source gap (N-08):** Validated at Meep 1.29.0, but the source
  inventory references 1.36.0 (`meep-136`) and `stable` docs (`meep-docs`).
  No 1.29.0-specific source entry exists. Resolution scheduled (Phase 3.5).

## Verification
- Run: `python run_flux.py --resolution 20` (and `--resolution 40`)
- Checks flux balance between two monitor planes (1% tolerance)
- Source inventory entries: `meep-docs`, `meep-136`
