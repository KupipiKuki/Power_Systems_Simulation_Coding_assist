# Architect Audit — Round 1
## Power_Systems_Simulation_Coding_assist — technical accuracy review

Artifact of the architect/auditor role (owner decision 3, D-02). Reviewer-verbatim; no other repository file was modified by this review. Findings are for owner disposition.

---

## 1. Review header

- **Reviewer (name/handle):** Qwen3.8-Flash (designated architect/auditor, owner decision 3)
- **Model (loaded) — REQUIRED:** `Qwen3.8 Flash`, provider `opencode-go`, model ID `qwen3.8-flash` — *owner-attested from the session header; not independently verifiable by the reviewer (per template N-01 convention).*
- **Date:** 2026-12-23
- **Repo:** `Power_Systems_Simulation_Coding_assist`
- **Branch:** `codex/power-systems-simulation-0.1.0`
- **Review boundary:** declared `236092b`; executed at `d0f9c9d`. Verified the delta between the two touches only `docs/handoffs/Architect_Round1_Handoff.md` and `docs/implementation_plan.md` (`git diff --stat 236092b..d0f9c9d`) — the package under review is byte-identical to the declared boundary.
- **Prior review:** QA/QC Round 1 (`docs/handoffs/QA_QC_Round1_Report.md`) — dispositions its §8.1 corrections and confirms them below.
- **Method:** static review per handoff §7 — no backend was re-executed. External evidence retrieved on 2026-12-23: all 35 source URLs (17 MathWorks pages rendered via the in-app browser because MathWorks returns HTTP 403 to scripted clients — the 403 is bot-blocking, not a broken citation); GitHub raw/API content at the pinned commits; PyPI release pages; plus two converter reference pages that are *not* in the inventory (basis of AR-05). Full Draft 2020-12 validation run locally with `jsonschema` (present on host per QA report A3).

---

## 2. Handoff §5 verification commands — all executed

| # | Command | Result | Match |
|---|---------|--------|-------|
| 1 | `check_package.py` | `Package check passed: 35 sources, 11 records. …` exit 0 | Yes |
| 2 | All 7 `validation.json` loop | All `schema_version=1.0.0`; statuses `passed`×6, `partial`×1 | Yes |
| 3 | Status/evidence counters | 7 `verified-runtime`, 4 `verified-source`; 7 `Observed-working`, 4 `Official-current`; 11 records, 35 sources | Yes |
| 4 | ParaEMT grep | `"status": "partial"` with non-empty `status_reason` | Yes |
| 5 | Simscape artifacts grep | both `.slx`/`.mat` `in_repo:false` each with `waiver_reason` | Yes |
| 6 | Source URL spot-check | All 35 ISO-dated; all 35 URLs resolve (method above) | Yes |
| 7 | `verified-runtime` in record schema | Present in `status` enum (`record.schema.json:4`) | Yes |
| 8 | Negative tests (scratch copy, repo untouched) | 3/3 injected defects rejected, exit 1: bad status enum; missing `waiver_reason` ×2; `in_repo:true` ghost file not found. Combined with QA A1 (4/4), enforcement is genuine across all conditional paths | Yes |

Additional reviewer-added checks (not in handoff):

| Added check | Result |
|---|---|
| Full JSON Schema 2020-12 validation of all 7 `validation.json`, all 11 records, and `sources.json` with `Draft202012Validator` + `FormatChecker` | **All 19 artifacts valid.** Phase 2.2's successor validator will pass on first run; no hidden conditional violations |
| `source_sha256` in `simscape_rc/validation.json` vs committed `run_simscape_rc.m` blob | **Byte-exact match** (`a55662f5…915666`, 5936 bytes, committed as LF) |
| Arithmetic/consistency of every recorded number against its script and cross-document claims | See §6; one omission (AR-10), no contradictions found |
| ParaEMT pinned driver defaults vs recorded parameters | Match (see §6.4) |

---

## 3. Citation accuracy (records.json vs cited sources) — Q5

**All 35 sources resolve and all 11 records' `source_ids` reference existing entries** (checker-enforced; independently re-verified).

Title/URL accuracy of the 17 MathWorks sources: 14 reference/guide pages match their live titles verbatim (`simscape.addConnection`, `Capacitor`, `Resistor`, `Electrical Reference`, `Solver Configuration`, `Controlled Voltage Source`, `Voltage Sensor`, `Programmatic Modeling Basics`, `View and Access Logged Simulation Data`, `To Workspace`, `Step`, `Essential Electrical Modeling Techniques`, plus the three landing pages `MATLAB/Simulink/Simscape Electrical Documentation`). Two deviations:

1. **`simscape-converters` (sources.json:313-325)** — URL is the *Utilities library listing page* (live title "Utilities - MATLAB & Simulink"), not a converter reference page; it contains no port-name information, while the entry's topics claim "converter ports" and `records.json:85` leans on it for the converter port names actually used. The authoritative pages are `simscape/ref/pssimulinkconverter.html` (programmatic **Port: input**) and `simscape/ref/simulinkpsconverter.html` (programmatic **Port: output**) — both verified; the recorded values are correct, the pointer is wrong. → **AR-05 (Low)**
2. **`simscape-migration` (sources.json:51-63)** — title truncated: live page is "Upgrade Specialized Power Systems Models **to use Simscape Electrical Blocks**". Content and URL correct. → folded into **AR-05** as a title-precision nit.

Version-pinned sources verified against content, not just resolution:

| Source | Verification |
|---|---|
| `dpsim-130` | `pypi.org/project/dpsim/1.3.0/` resolves. Note: the git tag `v1.3.0` resolves to commit `52449b38`, while `46901dd` is the **"chore: release 1.3.0"** commit (2026-08-14). The claim "1.3.0 wheel source commit 46901dd" is supportable (release-bump commit, file present at that revision) but not derivable from the tag alone. → **AR-11-adjacent INFO (AR-13 below)** |
| `dpsim-130-python` | Blob `examples/Python/Tutorials/05_comparing_domains.py` exists at `46901dd`; content verified against `run_rc.py` (§4.2) |
| `paraemt-d79d735` | Blob `main_step1_simulation.py` exists; defaults verified (§6.4) |
| `pyspice-15`, `ngspice-45`, `meep-136`, `openems-037`, `mufem-0863` | All resolve (200). openEMS `v0.37.0` release confirmed via GitHub API (published 2026-10-09); mufem commit `e4f953c5…` cited inside `mufem_charged_cube/validation.json:14` verified: exists, `Examples/Quick_Start_Charged_Cube` contains `case.py`, `cube.msh`, `setup.py`, `README.md` — matches `backend_validation.md:52` reproduction text. That commit is absent from the source inventory → **AR-07 (Low)** |
| `companion-library` | Repo resolves; audit revision `a6c1f736…` exists (2026-12-15) |

No broken, fabricated, or misleading citations found. Two wording nits: root `accessed: 2026-12-17` and `manifest.source_check_date` predate eight per-entry `accessed: 2026-12-19` values (define semantics or refresh — **AR-12**, Info).

## 4. API / signature accuracy — Q1, Q3

### 4.1 Simscape (all verified on the live R2026b pages, 2026-12-23)

| Claim | Source says | Verdict |
|---|---|---|
| `simscape.addConnection(block1,port1,block2,port2[,"autorouting",autoOption])` | Both overloads verbatim | **Exact** |
| "nondirectional for conserving ports" | "Conserving connections are nondirectional" | **Exact** |
| Resistor/Capacitor at `fl_lib/Electrical/Electrical Elements/…` | `add_block` snippets verbatim on both pages | **Exact** |
| Ports `p`/`n` on Resistor, Capacitor, CV Source, Voltage Sensor | Ports table labels are `+`/`−`, but the **Programmatic Use** entries read `Port: p` / `Port: n` (addConnection page says explicitly: "port names are `p` and `n` … different than the port labels") | **Confirmed** (initial label-only reading was a false alarm; resolved with expanded sections) |
| Params `R` (Resistor); `c`,`r`,`g` (Capacitor — script sets all three) | `Parameter: R`; `Parameter: c / r / g` | **Exact** |
| CV Source `vT` input; Voltage Sensor `V` output; Electrical Reference `V` | `Port: vT`; `Port: V`; `V — Voltage is zero` | **Exact** |
| Solver Configuration port `port` at `nesl_utility/Solver Configuration` | Path verbatim on the page; port name `port` used verbatim in MathWorks' own `simscape.addConnection` example (`…,"MyModel/Solver Configuration","port"`). Note: the Ports *table* shows the display name `Port_1` | **Confirmed** (the pilot's `addConnection(...,"port",...)` is the documented usage) |
| Converter ports `input` (PS-Simulink) / `output` (Simulink-PS) | Programmatic names `Port: input` / `Port: output` on the dedicated reference pages; `validation.json` "source_edit" and README §"Evidence" describe discovering `PS`→`input` at runtime — consistent with the label-vs-name distinction; **but the cited inventory source is the wrong page** | **Values confirmed / pointer wrong → AR-05** |
| "One Solver Configuration per topologically distinct physical network; electrical network requires Electrical Reference" | "Each topologically distinct physical network in a diagram requires exactly one Solver Configuration block" (Essential Electrical Modeling Techniques); "A model with electrical elements must contain at least one Electrical Reference block" (Electrical Reference page) | **Exact** |
| `out.get(variableName)` + To Workspace `VariableName`/`SaveFormat`/`Timeseries` | SimulationOutput documented; all three names present on the To Workspace page once expanded | **Confirmed** |
| `run_simscape_rc(outputDir)` record signature vs committed script | Function signature identical; all `add_block` paths/port names/params in the script match the verified documentation set | **Exact** |

### 4.2 DPsim 1.3.0 (Q3)

`run_rc.py` usage verified line-for-line against the official 1.3.0 source at the cited release commit:

- `dp.emt.SimNode`, `dp.emt.SimNode.gnd`, `dp.emt.ph1.VoltageSource/Resistor` — used identically in `05_comparing_domains.py` (`ns.SimNode`, `ph1.VoltageSource` with `ns=dpsimpy.emt, ph1=dpsimpy.emt.ph1`); `dp.emt.ph1.Capacitor` corroborated by `EMT/EMT_Ph1_Capacitor.h` at the same commit and the same binding pattern.
- `set_parameters(V_ref=complex(1,0), f_src=…)`, `set_parameters(R=…)`, `set_parameters(C=…)`; `connect([a,b])`; `SystemTopology(f, nodes, comps)`; `set_domain(Domain.EMT)`; `set_time_step`/`set_final_time(0.06)`/`add_logger`/`run` — all appear in the pinned example with the same call shapes (including `set_final_time(0.06)`).
- `Logger.set_log_dir` and `log_attribute(name, "v", node)` — the `"v"` node-voltage attribute token is used in **10 places across 7 official 1.3.0 Python examples** (`01_first_simulation.py`, `03_two_bus_network.py`, `04_applying_a_fault.py`, …).
- Step choices 20/10 µs match the record note and validation runs; `--output` must be fresh (`output.mkdir()`), matching the documented invocation.

**Verdict: correct API for the pinned version.** The only residual is the tag-vs-release-commit provenance nuance (AR-13, Info).

### 4.3 Other backends

- **PySpice** `run_rc.py`: `Circuit`, `PulseVoltageSource`, `simulator("ngspice-shared")`, `transient(step_time=…, end_time=…, max_time=…)` — consistent with the PySpice v1.5 API surface cited; result-check thresholds (2 mV, finite/ordered arrays) match `validation.json` exactly. Note `simulator._ngspice_shared.ngspice_version` uses a private attribute — acceptable inside a pinned fixture, worth a comment for future robustness (Info, no defect ID).
- **Meep** `run_flux.py`: standard `mp.Simulation`/`PML`/`GaussianSource`/`add_flux`/`get_fluxes` usage; resolutions 20/40 match record and validation.
- **openEMS** `run_patch.py`: pins the tutorial by SHA-256 (`0ceb3c94…`) identical to `validation.json:13`; both edits are single-occurrence-verified string replacements; the recorded dip pair (2.435/2.445 GHz, −26.9/−28.3 dB) satisfies the script's own gate (`min < −10 dB`, shift ≤ 5%); **arithmetic re-derived: 10/2445 = 0.00408997… = recorded 0.00408998** ✓.
- **mufem** validation matches `backend_validation.md:52` (case path, energy 4.42709e-13 J, fresh-directory run contract).

## 5. Version scope accuracy — Q2

- **`simscape.addConnection` R2026b online docs:** every MathWorks page fetched renders with the **R2026b** banner as of 2026-12-23 — the "R2026b online documentation" labels across sources/records/manifest are current.
- **Introduced R2025a:** the addConnection page states "Introduced in R2025a" and "Since R2025a" — manifest (`manifest.json:21`), record (`records.json:12`), sources (`sources.json:217`), README and skill.md §2 all restate it consistently. **Accurate.**
- Foundation blocks' own pages say "Introduced in R2007a", supporting "documented as longstanding" (`records.json:37`). ✓
- `pyspice` "1.5", `ngspice` "45.2" — sources pin 1.5 docs and the 45 manual; validation records `libngspice0 45.2+ds-1` (Debian packaging of 45.2) — consistent.
- `meep` record scope "1.29.0" has **no inventory source at 1.29.0** (`meep-docs` is `stable`, `meep-136` is the declared reference-target only). Known open item **N-08**; record note discloses it honestly; remediation scheduled (plan §8 item 3.5). Confirmed still open, not mis-scopeled.
- `paraemt`/`mufem`/`openems` commit/release pins match across record ↔ sources ↔ validation ↔ manifest ↔ backend doc (four-way agreement re-checked).
- MATLAB "R2026a Update 2 / 26.1.0.3251617" appears identically in all five locations; QA A2 corroborated the installation via `VersionInfo.xml`. ✓

## 6. Validation record internal consistency — Q4

**6.0 All 7 records are valid under full Draft 2020-12 semantics** (§2 added checks) — not just the checker subset.

| Record | Numbers re-derived from their own data | Status |
|---|---|---|
| `simscape_rc` | samples 605; `maxAbsError 9.9225e-6 ≤ tolerance 0.02`; record note "9.923 µV across 605 samples" matches `observed_results` and `independent_waveform_check`; R/C/step/tau/stop/maxStep(=tau/100)/solver all match `run_simscape_rc.m`; `source_sha256` matches the committed blob byte-for-byte; both `waiver_reason`s complete | **Consistent** |
| `dpsim_rc` | runs 20/10 µs ↔ record note; both errors ≤ 5e-4 tolerance; first-20 ms exclusion ↔ script `settled` filter | **Consistent** (drive-error leg not recorded → AR-10) |
| `pyspice_rc` | 619 samples ≈ 6 ms/10 µs + 19; error 5.5e-6 ≤ 2e-3; warnings list matches record note "backend compatibility warning" | **Consistent** |
| `paraemt_two_area` | see 6.4 | **Consistent** |
| `meep_vacuum` | imbalances 3.4e-7/3.9e-7 ≤ 0.01; resolutions 20/40 ↔ script choices ↔ manifest | **Consistent** |
| `openems_patch` | dip pair, 0.409% shift, −10 dB gate all re-derived (4.3) | **Consistent** |
| `mufem_charged_cube` | case path, pinned commit verified upstream; energy value matches backend doc | **Consistent** |

**6.4 ParaEMT `partial` — is the `status_reason` accurate for the 77.5% delta? Yes.**
The reason's three numbers are exactly the `comparison` fields (0.00063 → 0.063%, 0.001937 → 0.194%, 0.77548 → 77.5%); the exclusion window "50 ms after the generator trip" matches `trip_time_s 1.0` + scope text (before 0.999 s / after 1.05 s); sample counts re-derive from the *pinned upstream driver*: `ts=50e-6`, `Tlen=10`, `DSrate=10` → 10 s / 0.5 ms + 1 = **20001**; refined `ts=25e-6`, `Tlen=2`, `DSrate=20` → 0.5 ms interval preserved → 2 s / 0.5 ms + 1 = **4001**; `systemN=6` is labelled "2-area" in the driver comment; `t_gentrip=1`. The manifest (`examples`, `known_gaps`) and `backend_validation.md:34` carry identical numbers. **D-22's original defect was the `passed-with-scope-limit` token; the reclassification to `partial` + `status_reason` is the accurate fix, applied correctly.**

**6.5 Simscape `passed` with `evidence_level=Observed-working` while artifacts are waived out-of-repo (N-05) — supportable? Conditionally, yes.**
The claim is *supported* for the parts the package carries: the exact script (SHA-verified), the exact environment, the check definition, and the recorded results — all internally consistent and mutually corroborated by three documents plus QA A2's install corroboration. It is *not independently re-derivable* by a third party, because the `.slx`/`.mat` are owner-held. That is precisely what N-05 says; the in-repo response (explicit `in_repo:false`, per-artifact `waiver_reason`, `remaining_gaps` entry, schema-enforced waiver, Phase 3.1 scheduled) is the honest way to hold such evidence under this repo's rules. **Assessment: `Observed-working` is defensible at HEAD given disclosure, and `verified-runtime` correctly stays gated behind a schema-valid record — but the claim must not be quoted without the waiver until Phase 3.1 vendors or re-scopes the artifacts.** (Note the stronger of the two legs — the script hash — matches at the byte level.)

**6.6 `verified-runtime` × 7 including one `partial` validation.** This is by design (`records.json:208` note, decision-4 vocabulary): `verified-runtime` gates on *schema-valid evidence existing*, not on *all checks passing*; D-13's fix required exactly this separation. Internal consistency holds. One consumer-confusion risk remains — downstream readers may equate `verified-runtime` with `passed` — to be handled in the AR-01 rewrite by stating the convention where the evidence table lives (AR-12b, Info).

## 7. Schema design assessment — Q6

**`validation.schema.json` is well-conceived overall.** Strengths: closed status + evidence vocabularies matching `docs/implementation_plan.md` §2 and `schemas/README.md` to the token; conditional requirements (`partial`/`failed` → `status_reason`; `Observed-working` → `environment`) are the right minimal semantics, match the checker's hardcoded subset, and *survive full 2020-12 validation on all 7 records*; the `in_repo`/`waiver_reason` mechanism converts N-05 from a hidden hole into a machine-enforced disclosure; `additionalProperties: true` at the top level **is the correct choice** for seven heterogeneous backends — pinning `runs[]` shapes into the shared schema would force schema edits per fixture, contrary to the documented subset philosophy; the artifacts sub-object stays closed (`required: bytes+sha256`, lowercase-hex pattern).

Assessed defects:

1. **No date field required, but the repo's own definition demands one.** `implementation_plan.md:40` and `skill.md:66-68` define `Observed-working` as including a **date**; the schema's required list omits it, and **6 of 7 records carry no date at all** (only `simscape_rc` has `review_date`). Without a required date, "when was this re-attested last" is unauditable — exactly the class of drift this audit had to reconstruct externally. → **AR-02 (Medium)**: add `review_date` (or `date`) to required and populate 6 records; bump `schema_version` accordingly.
2. **Artifacts description overstates the rule.** `validation.schema.json:40` says "every artifact listed here MUST exist in the repository" while the same object's `in_repo:false` + waiver branch permits non-vendored artifacts — the description contradicts the design and the checker. → **AR-08 (Low, wording)**.
3. **Digest pinning is not uniformly modeled.** Simscape pins via `artifacts{}` (enforced), openEMS pins via top-level `*_sha256` fields (invisible to artifact enforcement), mufem pins only a commit, DPSim/PySpice/Meep pin nothing. The schema permits all four shapes; the result is that equivalent evidence gets different integrity treatment. → **AR-08 (Low)**, merge with #2; fold normalization into Phase 3.3 (PROVENANCE.md).
4. Minor: `environment` description says "Recommended" while the allOf makes it *required* for Observed-working (harmonize wording); `$id` is a bare filename (fine for internal use; make absolute if ever published).

**`record.schema.json` / `source.schema.json`:** status enum now includes `verified-runtime` with checker-side cross-enforcement (verified-runtime ⇒ Observed-working ⇒ validation_run exists + schema-valid) — sound design that puts the invariant in the tool rather than trusting the data. `additionalProperties:false` closure on records/sources vs open validation records is the right asymmetry (immutable citation metadata vs heterogeneous run results). Known open items D-27 (three different `schema_version` labels, now a fourth family: validation `1.0.0`) remain scheduled.

## 8. QA/QC §8.1 corrections verification (scope item)

All 8 required handoff corrections were verified as applied in `QA_QC_Round1_Handoff.md` @ HEAD: N-01 template placeholder+attestation ✓ (`QA_QC_Template.md:13-20`); N-02 boundary restated to `c76b224`/34 files with commit list matching ✓; check 11 now `grep -n` ✓ — **but its expected output is stale**: the disclaimer sentence was on line 5 of the old README; after the Phase 2 rewrite of `schemas/README.md` the same sentence sits in the final paragraph (line 24) — a reviewer running it today gets a line mismatch (AR-04b, folded into AR-04); D-03 rewritten without "1 of 7" ✓; D-01/D-09/D-16/D-17/D-22/D-24/D-29 rewrites ✓ verbatim per §8.1 wording; D-26 deleted with refutation preserved and the residual `.gitattributes` concern restated ✓; N-04–N-09 added with N-04 Critical / N-05 High ✓; D-30 rescoped beyond-parity, D-15 fixture-scoped ✓.

Related drift (AR-09): D-26's refutation was true at `c76b224` (all-CRLF). At the architect review HEAD the picture changed — **36 LF / 3 CRLF / 3 mixed** text blobs (mixed: `AGENTS.md`, `schemas/source.schema.json`, `tools/search_catalogs.py`, each one stray CRLF line). The uniformity QA measured was already lost; no `.gitattributes` owns the policy.

## 9. Defects found (architect register)

Severity: **M** = medium (fix before closing the related phase gate), **L** = low, **I** = info.

| ID | Sev | File:line | Description |
|---|---|---|---|
| AR-01 | M | `simulation_library/skill.md:70-72, 109-113` | **Authoritative skill contradicts HEAD data.** §3 instructs "Until then, treat all existing `Observed-working` labels as un-attested" and §6 still asserts "No validation schema (N-04) … status vocabulary is inconsistent" — both were superseded by `236092b` (schema exists; all 7 records schema-valid; reclassified). An agent loading the skill today would reject the runtime evidence the catalog advertises. The Phase 2 commit changed the data layer but not the instruction layer. Rewrite §3 caveat + §6 bullets to the Phase 2 reality; state the verified-runtime-vs-partial convention here (see §6.6) |
| AR-02 | M | `simulation_library/schemas/validation.schema.json:7` + 6 records | **Date is defined-in but not required-by the validation schema.** Plan §2 and skill.md §3 both require a date for `Observed-working`; 6 of 7 records have none. Add required `review_date`, populate it, bump validation `schema_version` |
| AR-03 | L | `docs/implementation_plan.md:23, 25` | §1 snapshot table stale: "11 records, all `verified-source`" and "no governing schema (N-04)" — contradicted by §7 (2.1/2.7/2.8 Done) and by the data at the same HEAD |
| AR-04 | L | `README.md:23`; `docs/handoffs/QA_QC_Round1_Handoff.md:118-119` | README describes `schemas/` as "record and source schemas" — omits `validation.schema.json`. Corrected-handoff check 11's expected output ("Line 5") is stale after the README rewrite (sentence now in final paragraph; `grep -n` still matches, so the check passes with a mismatched expectation) |
| AR-05 | L | `simulation_library/references/sources.json:313-325, 51-63` | **Citation precision:** `simscape-converters` points to the Utilities listing page (title mismatch; no port names) instead of `ref/pssimulinkconverter.html` + `ref/simulinkpsconverter.html`, which verbatim document the programmatic names `input`/`output` the pilot uses. `simscape-migration` title is truncated. Recorded values are correct; the pointers should name the supporting pages |
| AR-06 | L | `simulation_library/examples/simscape_rc/*`; git state | **Line-ending drift vs SHA pin.** `run_simscape_rc.m` is committed as LF (pin matches the blob byte-for-byte ✓), but `core.autocrlf=true` means a fresh Windows checkout converts to CRLF, after which the recorded `source_sha256` no longer matches the *working-tree* bytes. D-26-era uniform CRLF also no longer holds at HEAD (36 LF / 3 CRLF / 3 mixed; mixed: `AGENTS.md`, `schemas/source.schema.json`, `tools/search_catalogs.py`). Record that pins are blob-level, and prioritize the already-scheduled D-15 `.gitattributes` before any byte-identity fixture work |
| AR-07 | L | `examples/mufem_charged_cube/validation.json:14`; `references/sources.json:184-196` | mufem evidence pins commit `e4f953c5…` (verified: exists; case dir contents match the doc) but `mufem-source` in the inventory says "revision not pinned" — the operative pin is un-cataloged. ParaEMT's equivalent has its own `Official-versioned` entry (`paraemt-d79d735`); add the parallel mufem entry |
| AR-08 | L | `schemas/validation.schema.json:40`; `examples/openems_patch/validation.json:13-14` | Digest-pinning modeled three ways (closed `artifacts{}` / top-level `*_sha256` / upstream commit only), so equivalent evidence has unequal integrity enforcement; artifacts description text contradicts its own waiver mechanism (see §7.2–7.3) |
| AR-09 | I | `examples/dpsim_rc/validation.json` | Script asserts a drive-side tolerance (2e-5 V on the source waveform) not reflected in the record (only load `tolerance_V` recorded); one check leg is evidence-invisible |
| AR-10 | I | `docs/backend_validation.md:54`; `records.json:159-173` | Meep 1.29.0 (the validated version) has no dedicated inventory source while the doc still says "compatible with the 1.36 release" — restates **N-08** as still open and correctly scheduled (Phase 3.5); no new action |
| AR-11 | I | `manifest.json:5`; `references/sources.json:3` | `source_check_date 2026-12-17` / root `accessed 2026-12-17` predate eight `2026-12-19` per-entry accesses; define the field semantics (first vs latest inventory touch) or refresh |
| AR-12 | I | `references/sources.json:399-425`; `github.com/sogno-platform/dpsim` | DPsim provenance nuance: git tag `v1.3.0` → `52449b38`, cited `46901dd` is the `chore: release 1.3.0` commit (file present, API identical at both). "1.3.0 wheel source commit" is supportable but not tag-derivable; state the relationship in one clause to pre-empt a future audit tripwire |

## 10. Answers to handoff §6, in one line each

1. **Simscape block paths/params/ports** — Yes, all verified on the live R2026b pages, including the label-vs-programmatic-name distinction (`+`/`−` labels, `p`/`n` names, `input`/`output` converters, `port` for Solver Config) that the records depend on; one source pointer needs correcting (AR-05).
2. **Version scope** — R2025a introduction and R2026b-citation claims are accurate on all fetched pages; manifest consistent; Meep is the only scope without a version-matched source (N-08, open by design).
3. **DPsim API** — Yes: `dp.emt.SimNode`, `dp.emt.ph1.VoltageSource/Resistor/Capacitor`, `"v"` logging, `V_ref/f_src/R/C`, `SystemTopology`, 0.06 s final time all match the official 1.3.0 sources at the cited release commit.
4. **Validation consistency** — All 7 fully schema-valid; ParaEMT's `partial` reason is numerically exact against its own data and the pinned upstream driver; Simscape's `Observed-working` is defensible under explicit waiver (AR-01/AR-06 conditions attached).
5. **Citations** — 35/35 resolve; content spot-verification at pinned commits all positive; two pointer/label imprecisions (AR-05, AR-07), no false citations.
6. **Schema design** — Sound closed-vocabulary + conditional + waiver design; two real gaps (no required date AR-02; self-contradicting artifacts description and split pinning styles AR-08); `additionalProperties: true` is the right call for heterogeneous backend results.

## 11. Verdict

**PASS WITH FINDINGS.**

The technical evidence layer — the part QA/QC Round 1 could not reach — holds: every API name, signature, parameter, port, block path, version claim and pinned URL that this audit could verify against the cited documentation **verified true**, including two claims that initially looked wrong (label-vs-programmatic port names) and proved correct on deeper reading. No fabricated or broken citation, no contradictory recorded number, and no unsupported version claim was found among 11 records, 35 sources, 7 validation records and 5 example scripts. The defects found are all instruction-layer staleness (AR-01), schema completeness (AR-02), citation/pointer precision (AR-05/07), and hygiene drift that was already predicted (AR-06 vs D-26's residual note).

## 12. Required corrections (for owner disposition)

**Before closing the Phase 2 gate:**
1. **AR-01** — rewrite `skill.md` §3 caveat and §6 bullets to the post-`236092b` reality (schema exists; records reclassified; state the verified-runtime/partial convention explicitly).
2. **AR-02** — add required `review_date` to `validation.schema.json`, populate the 6 undated records, bump validation `schema_version`; extend `check_package.py` subset accordingly (the schema-README rule "no new keywords without extending the checker" applies).

**Next documentation touch (Phase 1 artifacts work, low cost):**
3. **AR-03/AR-04** — refresh plan §1 table rows, README schemas bullet, and the corrected handoff's check-11 expectation.
4. **AR-05/AR-07** — fix `simscape-converters` pointer (add the two converter reference pages), complete `simscape-migration` title, add an `Official-versioned` source entry for mufem commit `e4f953c5…`.

**Fold into existing phase items (no new schedule):**
5. **AR-06** — accelerate `.gitattributes` (D-15/2.5) to protect the existing SHA pins; document "blob-level pin" convention in `schemas/README.md`.
6. **AR-08** — normalize digest pinning into `artifacts{}` when Phase 3.3 (PROVENANCE.md) runs; fix the artifacts description wording.
7. **AR-09–AR-12** — one-line edits at the next touch of the respective files.

**No re-execution of any backend is required by this review** (consistent with handoff §7 and the owner's attestation of the prior validation data).

---

*End of architect audit round 1.*
