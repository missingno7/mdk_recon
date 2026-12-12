# Decisions (architectural and methodological)

Each entry: date, decision, evidence, alternatives considered. Changes to the verifier or function inventory
must be recorded here with justification and review.

- 2026-12-12 D1: Project layout and integrator model adapted from cyberstorm_recon (Watcom 10.6 Win32 PE):
  one integrator (supervisor session) owns config/docs/ledger/commits; workers own disjoint lanes.
- 2026-12-12 D2: Result classes STRICT / RELOC_NORMALIZED / EQUIVALENT / UNRESOLVED are kept separate; only
  STRICT counts as matched (AGENTS.md).
- 2026-12-12 D3: Primary matching target provisionally MDKD3D.EXE (GOG primary executable, latest build date);
  MDK95/MDK3DFX are secondary corroboration oracles. To be confirmed after toolchain/external research.
- 2026-12-12 D4: Reproducing toolchain = base Watcom C/C++ 11.0 (`C:\tools\watcom-11.0`, not Updates), WCC386
  (C front end), profile `base` = `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`; runtime CLIB3R/MATH387R/EMU387;
  WLINK 11.0. Evidence: research/toolchain (116 release-exclusive CLIB3R members, 10.6 loses 3 of 9 game probes,
  only WLINK 11.0 reproduces the PE header properties). Status: reproducing configuration, historical identity
  strongly supported. Per-module deviations expected (debug-style frames, frameless raster code, hand assembly).
- 2026-12-12 D5: Primary matching oracle FROZEN as GOG `MDKD3D.EXE` (sha256 fabf7169…). Evidence: GOG primary
  play task; latest build (1997-06-30); all 95 Godot and 47 SDL function addresses and 13/13 string references
  verify on it and on neither other PE (research/external). MDK95 and MDK3DFX remain secondary oracles for
  corroboration of shared code (the same source compiled into three images). The 1996 demo (DOS LE, debug-style
  build) and the PS1 build are evidence sources, not oracles. Open: whether GOG's file equals the original 1.1
  retail file (Q1); no conflicting evidence found.
- 2026-12-12 D6: Name provenance classes: `original` (from MAIN.SYM or an embedded path/diagnostic string,
  with crosswalk evidence), `label` (reconstructed by us or external projects), never mixed silently.
  `config/symbols.json` records the class and evidence per symbol.
- 2026-12-12 D7: Installed reviewed inventory (build/infra/functions_proposed.json → config/functions.json,
  sha256 6bf041b7…). Changes vs bootstrap: +48 starts, 7 ends changed, runtime library 7,224 → 46,612 bytes
  (Watcom 11.0 CLIB3R/MATH387R/EMU387 member matches), 97 `asm-candidate` extents (29,077 bytes; frameless raster
  code with 600-byte stride, carry stepping) excluded from game C pending authorship evidence, 589 unknown bytes.
  The 103,868-byte extent at 00440BC8 is kept as ONE function: single frame, single return, 6 switch tables
  explain 23,185/23,187 instructions (script VM interpreter). Review: supervisor, evidence in
  build/infra/inventory_changes.md (regenerable via tools/funcmap.py). No accepted matches existed.
- 2026-12-12 D8: `config/symbols.json` seeded with 467 working labels (status `label`, research/labels); labels do
  not bind relocations in the verifier. Original names from the PS1 crosswalk will be added as status
  `original-candidate` after review.
- 2026-12-12 Observation: path-string anchors (tools/tumap.py) appear in near-alphabetical order of file stem
  across main/ and share/ (abortcon, allocenm, chunks, demo, endlev, fall_3d, …, setupob, soundset, tr_alcmd),
  suggesting WLINK was given objects in alphabetical order. `traverse.c` at 0041970c and `optd3d.c`/`finish.c` at
  the end are exceptions to explain. Hypothesis H-LINKORDER; to test with the PS1 file list.
- 2026-12-12 D9: Inventory correction APPROVED: [00404aff,00404b00) padding + [00404b00,00404b30) data-in-code
  (object_prefix) replacing padding/unknown; evidence build/infra/inventory_changes3.md (loop at 004052d4:
  stride 12, bound 4, three HIGHLOW float loads; four float32 triples). Implemented as a reviewed override consumed
  by tools/funcmap.py so that regeneration reproduces it.
- 2026-12-12 D10: Struct packing: game structures are 1-byte packed (chunk 0x1aa, player 239). `-zp1` changes no
  code bytes in 25 pilot TUs (build/infra/packing.md), but a global -zp1 would also repack Win32/DirectX header
  structures. Decision: base profile unchanged; game struct declarations in shared headers use
  `#pragma pack(1)` … `#pragma pack()`. Revisit if renderer TUs show DirectX structures at packed offsets.
- 2026-12-12 D11: Shared headers live in `src/include/`. Prefer original header names known from the PS1 build
  (MDK.H, CHUNKS.H, TRAVERSE.H, CONTROL.H, DRAWTRI.H, 3D_SND2.H, STREAM.H → lower case) when contents correspond;
  types only once across the codebase; per-TU static declarations stay in the TU.
- 2026-12-12 D12 (owner): Models — gpt-6.3-astra for hard reasoning, infrastructure and integration; gpt-6.2-sol
  / gpt-6.1-sol allowed as fallback and for token-efficient matching lanes; gpt-6-luna for mechanical tasks.
  Trial: wave-2 lanes platform01, render01, movie01 on gpt-6.2-sol high vs astra lanes; compare STRICT yield per
  lane and token cost before choosing the default for scaling.
- 2026-12-12 D13 (owner request): Tiered model routing with cost-per-match feedback. Supersedes the trial part
  of D12.
  - Metric: cost index per newly STRICT byte (`research/efficiency/tokens.py`; cached input 0.1, output 8.0,
    model weights astra 4, sol 1, luna 0.25 (assumed, calibrate)). Measured per lane and per escalation, recorded
    in `research/efficiency/lanes.csv`. Judge each tier by its *marginal* cost per STRICT byte against the rolling
    median of the current phase (last ~10 lanes), not by fixed thresholds: matching gets harder over time, so the
    baseline moves with it.
  - Tier 0, luna: mechanical work with a checkable output: replaying dry runs and receipts, binding-witness
    tables, header deduplication diffs, applying reviewed patches, extraction/crosswalk tables, report mining.
  - Tier 1, sol high: first pass on each matching lane (whole TUs).
  - Tier 2, astra high: escalation of what Tier 1 left, resuming from its candidate files and attempt log (never
    from scratch); plus infrastructure, integration, and research on systemic blockers.
  - Routing of residue (by `tools/parked.py` class): verifier/binding/boundary limits → central infra fix, not
    escalation; register/stack homes → astra with allocator tracing; shape/size mismatches → astra; plain
    RELOC_NORMALIZED with known targets → integration/luna.
  - Escalate a lane when Tier 1 leaves ≥ ~15% of its bytes unmatched with non-infra causes. Stop or park
    when a tier's marginal cost per STRICT byte exceeds ~3× the rolling median, or two consecutive rounds yield
    nothing; the residue is recorded and revisited only after new evidence or tools.
  - Promote sol to default for escalation, or astra to default for first passes, if the measured marginal cost
    ratios say so; re-evaluate after each wave.
- 2026-12-12 D13a (owner + external evidence): refine D13 tiers. retrobench.ai v0.4.15 (N64/IDO matching, byte-match %,
  5 targets, 25-build budget; self-reported, ±low double digits on hard targets): GPT-6.2 Sol 100/100/100/99/76,
  GPT-6.2 Astra 100/100/100/99.6/87, GPT-6 Luna 100/82/77/35/8 (last column = ~1,600-instruction -O2 function).
  So: sol is sufficient for leaf/mid functions (first pass stays sol); astra's advantage is concentrated in large,
  optimized, FP-heavy functions (escalation and the biggest TUs go to astra); luna is not used for matching, only
  for mechanical, verifiable tasks; terra is not a default (owner judgment; one cheap trial lane core24 finishing
  for the record). Top of that board are Claude Fable 5.2 / Gemini 4 Carbon/Neon (99.9) — not used here unless
  the owner opts in, e.g. for the 104 KB script interpreter (vm-01).
- 2026-12-12 D13b (owner): gpt-6.3-astra is the default for matching (measured $2.26/KB matched vs sol $2.34/KB,
  with higher completeness; prices $8/$0.40/$40 per 1M, unchanged from 6.2). Sol only for small simple TUs.
  Escalation is by reasoning effort, not by changing model family: high -> xhigh -> max -> persistent (no
  Fable/Gemini). artificialanalysis.ai (read 2026-12-12) Astra cost per Intelligence-Index task: high $1.95,
  xhigh $2.74, max $6.13, persistent $18.53; Terminal-Bench 4.1: 64.1 / 66.7 / 66.2 / 63.6 — xhigh is the
  cheap first escalation step; max/persistent only for the largest single functions (vm-01 interpreter).
  Luna: mechanical only. Terra: not used.
