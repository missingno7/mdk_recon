# Status

Live numbers come only from `python tools/verify.py` and `python tools/progress.py`; this file summarises.
Decisions: `docs/decisions.md`. Open questions: `docs/questions.md`. Provenance: `docs/references.md`.

## 2026-12-20 — final reconstruction campaign

1,169 of 1,170 game C functions STRICT (494,150 / 495,006 B), 1,130 closed, 39 pending-binding; assembly 97/97;
WinMain STRICT_RESTORED (GOG patch byte, D58). D39 311 discharges over 47 placements; 4 hypothesis data symbols;
certificates 21 OBJECT / 3 SEGMENT / .idata exact. Whole executable not identical: playable build differs in 74,456 of
671,232 bytes, the historical control in 41,352; every remaining difference classified. Baseline diff 141 gains,
0 losses. Port 9/9, soak 15/15. D56 runtime comparison blocked by a modified assets/gog/dxcfg.ini.
Decisions D62-D65. Full report: research/final1/FINAL_REPORT.md.

## 2026-12-19 — completion and cleanup campaign

1,166 of 1,170 game C functions STRICT (489,425 / 495,006 B, 98.9 %), 1,091 closed, 75 pending-binding; assembly
97/97; D39 277 discharges; certificates 21 OBJECT / 3 SEGMENT / 1 of 4 sections; WinMain in the separate
STRICT_RESTORED class (D58). Open: DAMP_ControlSnowBoard_ (exact with -on, D61 proposed), movie_timer_elapsed (D60
proposed), MemError_ (storage rule), WinMain (distributed-file patch). Cleanup: D59, 675 audit findings, tidy.py,
docs/engine. Full report: research/final1/REPORT.md.

## 2026-12-12 — bootstrap (milestone 1 in progress)

Done
- Assets hashed (`config/asset_hashes.json`, 137 files). Oracle locks for MDKD3D/MDK95/MDK3DFX (`config/oracles.json`).
- PS1 Japan (SCPS-10052): disc extracted; MAIN.SYM fully decoded (987 functions with params/locals, 906 globals,
  311 structs, 15 enums, 402 typedefs, 31k line records; C++ source `C:\psx\mdk\*.CPP`). MAIN.SYM matches the
  overlays but not exactly the shipped resident exe (shifted runs). `research/ps1/`.
- Cover discs: CDZone47 holds the Aug-1996 DOS/4GW demo `MDKDEMO.EXE` (no symbols, debug-style Watcom code,
  register ABI, inline x87); PC_GAMES.ISO has only an MDK movie. `research/demo/`.
- External: mdk-godot/mdk-sdl labels verify 100% on MDKD3D (95/47 function starts, 13/13 strings), 0% on the
  other PEs. mdk-recomp is EU PS1 with no symbols. All external names are reconstructed labels. `research/external/`.
- Toolchain: base Watcom C/C++ 11.0 WCC386 + WLINK 11.0, profile `-5r -s -oaxt -of+ -fpi` (D4).
  MDK95 has a large hand-assembly span renderer (TASM/MASM-like encoding). `research/toolchain/`.
- Infrastructure (ported from cyberstorm_recon): PE/OMF readers, oracle locks, Ghidra-backed function inventory
  (1,829 entries covering all 578,560 AUTO bytes), hashed compiler wrapper, strict comparator with relocation
  resolution, promote/verify/gate, 12 self-tests incl. negative controls. `docs/verification.md`.
- Primary oracle frozen: MDKD3D.EXE (D5).

In progress
- Infrastructure migration to Watcom 11.0 + inventory review (mdk-infra-2).
- PS1 → PC name/type crosswalk (mdk-xwalk); external label consolidation (mdk-labels).

Matching: 0 STRICT accepted yet (nothing published).
Pilot lanes (candidates/, not accepted): 6 lanes, 242 functions reconstructed in full-TU candidates
(sound/3d_sound.c, abortcon/allocenm/chunks, gifread/loadmats, mdkfopen/memblock+mem, options cluster,
readbin/savegame/demo/endlev). Plain verifier: 18 STRICT, ~180 RELOC_NORMALIZED; with unproven test bindings:
194 STRICT. Base profile needed no per-TU overrides; packing is 1 byte. Blockers are infrastructural (binding
rule, held boundaries, interior switch tables, data layout), addressed by infra-3 and research/datalayout.

## Next
1. Install 11.0 profile and reviewed inventory; install symbol DB (original + label classes).
2. Pilot matching lanes on TUs with path evidence across subsystems (share\ loaders, memory, options/menu,
   sound, VM, math), to validate the profile and the worker loop; then scale.
3. TU map from `..\mdksrc\` path strings + link order; data ownership.
