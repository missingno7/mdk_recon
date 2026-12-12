# Task: early MDK builds on magazine cover discs (1996 demo, possibly unoptimized)

Assets: `D:\Prog\mdk_recon\assets\PC_GAMES.ISO` and `D:\Prog\mdk_recon\assets\CDZone47.img`.
Your directories: `extracted/pcgames/`, `extracted/cdzone47/`, `research/demo/`.
Retail reference (read-only): `assets\gog\MDKD3D.EXE`, `MDK95.EXE`, `MDK3DFX.EXE` (Watcom C/C++32 10.x runtime,
WLINK 2.18 PE; contains `..\mdksrc\main\*.c` assert paths).

1. Find every MDK-related item on both images (the PC_GAMES.ISO listing shows e.g. `GAME\MAIN.EXE` 1,631,562
   bytes 1996-09-04 next to DOS4GW.EXE — verify whether that is MDK; search all directories, archives and
   installers; CDZone47.img format must be determined first (7-Zip 9.13 at `C:\program files (x86)\universal
   extractor\bin\7z` could not list it; check for raw/BIN, mode, offsets, or other image formats; `C:\tools\unar`
   exists)). Extract MDK items only, inventory with sizes, dates and SHA-256 (`research/demo/files.json`).
2. For each MDK executable: format (MZ/LE/LX/PE, DOS/4GW?), compiler banner and runtime, timestamps, embedded
   source paths, assert/diagnostic strings, debug info (Watcom debug info at the end of the file? WDBG / `$$TYPES`
   / CodeView / map?), exported/imported names. If Watcom debug information is present, extract it
   completely (function names, globals, types, line numbers, modules) into JSON.
3. Test the claim that the August 1996 non-interactive demo was compiled without optimization: show concrete
   code evidence (e.g. -od patterns: every local in memory, no register caching, redundant loads, frame
   setup), compare a few functions identifiable via shared strings with their retail counterparts in
   MDKD3D.EXE. Also determine calling convention (register -3r/-5r vs stack -3s/-5s) and floating-point mode.
4. Relationship to retail: which source files (by assert paths and strings) are shared, function correspondence
   estimate (method: strings xrefs, call-graph, constants), what changed. Produce `research/demo/
   correspondence.csv` (demo address, retail MDKD3D address if known, evidence, confidence).
5. Report how this build can help reconstruct retail source (names, types, unoptimized expression order).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
