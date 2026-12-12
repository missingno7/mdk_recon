# Research: complete translation-unit (object) map of MDKD3D.EXE

Goal: partition every game-code function of the canonical inventory (`config/functions.json`; kinds function,
asm-candidate; runtime-library and import thunks are outside) into original object files (TUs) with proposed
names, boundaries and evidence, so that matching can be scaled by TU with disjoint lanes.
Your directory: `research/tumap/` only (scratch `build/tumap/`). Read-only everything else.

Evidence available:
- Embedded `..\mdksrc\{main,share,d3d}\*.c` path operands per function: `python tools/tumap.py`, `tools/xref.py VA`.
- Pilot lanes determined real TU boundaries for several regions: `candidates/{pmem,pgif,palloc,psnd,popt,prdb}/
  REPORT.md` (+ their functions.csv / placements) — e.g. 3d_sound.c 00402B24..00403C70?, abortcon.c, allocenm.c,
  mdkfopen.c, mem.c/memblock.c, the options cluster (nine TUs), readbin.c, savegame.c, demo.c, endlev.c.
- PS1 original source file list and per-file function names: `research/ps1/sourcefiles.json`, crosswalk
  `research/crosswalk/names.csv` and `tu_order.csv` (PS1 names mapped to PC VAs with file stems).
- The Aug-1996 DOS demo's file names (`research/demo/sources.json`) and correspondence.
- Hypothesis H-LINKORDER: objects appear in roughly alphabetical order of file stem across main/ and share/
  (abortcon, allocenm, chunks, demo, endlev, fall_3d, ..., setupob, soundset, tr_alcmd), with exceptions
  (traverse.c at 0041970C; d3d/optd3d.c and finish.c near the end; 3d_sound.c first; WinMain near 0040272C).
  Test it rigorously; explain the exceptions (e.g. separate link groups for d3d\ files, renamed files).
- Object boundary signals: alignment/fill between functions (Watcom pads functions within an object
  differently from object starts? measure on the pilot-determined boundaries), data segment ownership (each
  object's CONST/_DATA/_BSS are concatenated by WLINK in the same object order — references from consecutive
  objects into DGROUP should be monotonic), static (non-public) helper usage, string literal pools per object.
- MDK95.EXE and MDK3DFX.EXE contain the same objects plus renderer-specific ones: comparing which code is shared
  and where the images diverge reveals renderer TUs (d3d\, 3dfx\ and software renderer modules) and object
  boundaries (a contiguous shared run that starts/ends together in all three images).

Deliverables: `research/tumap/tus.csv` (tu_name proposed, path (if known), first VA, end VA, n functions, bytes,
evidence, confidence), `research/tumap/functions.csv` (every function → TU), a short list of regions where the
boundary is uncertain, REPORT.md with the method, the link-order findings, the three-image comparison, and a
proposed lane partition for scaling: groups of TUs of ~4-8 KB game code each, ordered by expected difficulty
(leaf-heavy/simple first; huge VM function 00440BC8 and renderer/asm separately).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
