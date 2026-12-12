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
