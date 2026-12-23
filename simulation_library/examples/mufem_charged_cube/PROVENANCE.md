# Provenance — mufem charged-cube fixture

## Upstream source
- **Repository:** https://github.com/Raiden-Numerics/mufem
- **Pinned commit:** `e4f953c5e39cb8e32a25bc8edee52884a144082a`
- **Case:** `Examples/Quick_Start_Charged_Cube`
- **Case contents (verified by architect):** `case.py`, `cube.msh`, `setup.py`, `README.md`
- **License:** See upstream repository

## This fixture
- **Entry point:** None in-repo — requires upstream checkout at pinned commit (N-06)
- **Validation record:** `validation.json` (schema v1.1.0, status: `passed`)
- **Attested environment:** CPython 3.14.0, Windows x64, mufem 0.8.63 Community
- **Attestation date:** 2026-12-19

## Scope
- Execution and field export: **passed**
- Regression observable: electric energy = 4.42709e-13 J (shipped mesh: 1195 elements, 350 vertices)
- Mesh convergence: **open** — no mesh-refinement claim is made

## Reproduction
1. Clone upstream at pinned commit: `git clone https://github.com/Raiden-Numerics/mufem && git checkout e4f953c5`
2. Install mufem 0.8.63 wheel
3. Run `case.py` beside its mesh and setup files in a fresh directory
4. Source inventory entries: `mufem-0863`, `mufem-e4f953c`, `mufem-docs`, `mufem-source`
