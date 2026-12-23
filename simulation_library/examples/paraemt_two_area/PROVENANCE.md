# Provenance — ParaEMT two-area EMT fixture

## Upstream source
- **Repository:** https://github.com/NatLabRockies/ParaEMT_public
- **Pinned commit:** `d79d735a4a587d56c5b88187d1a499195b6b2b84`
- **Driver:** `main_step1_simulation.py`
- **Network:** system 6 two-area; 11 buses, 33 voltage channels
- **License:** See upstream repository

## This fixture
- **Entry point:** None in-repo — requires upstream checkout at pinned commit (N-06)
- **Validation record:** `validation.json` (schema v1.1.0, status: `partial`)
- **Attested environment:** CPython 3.11.18, Windows x64, upstream Python dependency pins
- **Attestation date:** 2026-12-19

## Status: partial
- Execution and settled-waveform comparison: **passed**
  - Pre-event max relative peak delta: 0.063%
  - Post-settling max relative peak delta: 0.194%
- Near-event waveform comparison: **failed**
  - Near-event max relative peak delta: 77.5% (50 ms after generator trip at t=1.0s)
- **Use for:** execution, initialization, and settled-waveform regression only
- **Do not use for:** pointwise transient accuracy in the near-trip interval

## Reproduction
1. Clone upstream at pinned commit: `git clone https://github.com/NatLabRockies/ParaEMT_public && git checkout d79d735a`
2. Install upstream requirements in Python 3.11
3. Run `main_step1_simulation.py` from the checkout
4. Source inventory entries: `paraemt-d79d735`, `paraemt-source`
