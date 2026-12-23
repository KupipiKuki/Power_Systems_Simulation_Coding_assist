# Provenance — PySpice/ngspice RC fixture

## Upstream source
- **PySpice:** https://github.com/PySpice-org/PySpice (v1.5)
- **ngspice:** https://ngspice.sourceforge.io/ (45.2)
- **License:** See upstream repositories (GPL-3.0 for PySpice, BSD-3-Clause for ngspice)

## This fixture
- **File:** `run_rc.py` — original work using PySpice API
- **Validation record:** `validation.json` (schema v1.1.0, status: `passed`)
- **Attested environment:** CPython 3.14.4, Ubuntu WSL x64, PySpice 1.5 / libngspice0 45.2+ds-1
- **Attestation date:** 2026-12-19
- **Warnings:** PySpice identified ngspice 45 as unsupported; ngspice did not find spinit

## Dependencies
- See `requirements.txt` in this directory
- Requires shared ngspice library (libngspice0)

## Verification
- Run: `python run_rc.py`
- Compares against analytic finite-rise RC response (2 mV tolerance)
- Source inventory entries: `pyspice-15`, `ngspice-45`
