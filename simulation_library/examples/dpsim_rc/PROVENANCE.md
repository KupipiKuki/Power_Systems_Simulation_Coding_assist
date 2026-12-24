# Provenance — DPsim RC EMT fixture

## Upstream source
- **Repository:** https://github.com/sogno-platform/dpsim
- **Pinned commit:** `46901dd0a76e63cb864fc959d4987ac4a83de19b` (release 1.3.0)
- **Reference example:** `examples/Python/Tutorials/05_comparing_domains.py`
- **License:** See upstream repository

## This fixture
- **File:** `run_rc.py` — original work, adapted from upstream patterns
- **Validation record:** `validation.json` (schema v1.1.0, status: `passed`)
- **Attested environment:** CPython 3.14.0, Windows x64, DPsim 1.3.0
- **Attestation date:** 2026-12-19

## Dependencies
- See `requirements.txt` in this directory

## Verification
- Run: `python run_rc.py --output <fresh-dir> --step 20e-6`
- Compares against 50 Hz analytic RC transfer function
- Source inventory entries: `dpsim-130`, `dpsim-130-python`
