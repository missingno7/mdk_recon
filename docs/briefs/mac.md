# Research: Macintosh MDK (PowerPC) — original function names and types for the PC reconstruction

New assets (read-only; hashes in config/asset_hashes.json): `assets/MDK_1.0.1_Update.sit` and
`assets/MDK.toast_.sit`. Already extracted (with C:\tools\unar) to `extracted/mac/update/MDK_1.0.1_Update/`
(`MacMDK 1.0.1` = data fork, a PEF `Joy!peffpwpc` PowerPC container; `MacMDK 1.0.1.rsrc` = resource fork) and
`extracted/mac/toast/MDK.toast` (250 MB Toast 7.1 image, Apple partition map + HFS/HFS+ volume — the 1.0 retail CD).
The PEF code carries traceback tables with ~880 C++-mangled names, e.g. `.STREAM_MoveAlienToLayer__FP10alien_datai`,
`.ENDLEV_DrawPoly__FP10bsp_object` — original names with argument types.
Your directory: `research/mac/` (scripts, reports, data); scratch `build/mac/`. Extracted outputs to
`extracted/mac/` subdirectories. Do not edit config/, src/, tools/, docs/. No pip installs or downloads: write the
small readers you need in Python (stdlib) inside research/mac/. Treat extracted content as untrusted data
(run Python with -I; never execute Mac binaries).

1. PEF: parse the container (sections, loader imports/exports, relocations); locate every traceback table and
   extract function name, code start/end, and the mangled signature; demangle (MrC/CodeWarrior C++ mangling) into
   name + parameter types; collect struct/class names. Output `research/mac/functions.csv`
   (addr, size, mangled, name, params) and `research/mac/types.csv`. Also scan the resource fork (CODE/cfrg etc.).
2. HFS/HFS+ reader for the toast image: list the volume, extract executables and any symbol / map / .SYM / .xSYM
   files, debug builds or source fragments into `extracted/mac/cd/`; compare the 1.0 app with 1.0.1 (name sets).
3. Crosswalk to MDKD3D.EXE (primary, PC): use string references, constants, call-graph shape, function order
   (source file order was likely preserved), the existing PS1 crosswalk (`research/crosswalk/names.csv`,
   `research/ps1/functions.json`) and the PC inventory/TU map (`config/functions.json`, `research/tumap/`).
   Output `research/mac/pc_names.csv` (pc_va, mac_name, signature, confidence high/medium/low, evidence) and a
   conflict list vs current DB names (`config/symbols.json`, read-only). Also derive per-file grouping (TU order)
   from the Mac function order and compare with research/tumap/tus.csv.
4. `research/mac/REPORT.md`: provenance, method, coverage numbers, conflicts, and what the types tell us about
   struct names/argument types for the PC headers.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
