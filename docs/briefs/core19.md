# Matching lane `core19`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core19/` and `build/core19/` (set `$env:MDK_SCRATCH='build/core19'`).

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries and names are proposals — confirm or correct them with evidence, report corrections):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| hud | - | 00420830 | 0042112f | 7 | 2303 | high | PS1 HUD sequence. DOS hud.c and retail display labels. |
| password | - | 0042c540 | 0042d21a | 2 | 3290 | high | PS1 PauseCode and code alphabet strings. |
| perfchec | ../mdksrc/main/perfchec.c | 0042d3d0 | 0042d9be | 2 | 1518 | high | FAILWAIT and performance strings. |

If a TU in this list was already reconstructed in a pilot lane (`candidates/{pmem,pgif,palloc,psnd,popt,prdb}/`), skip it and say so. Goal: as many functions STRICT (closed or with clearly evidenced bindings) as possible, readable genuine source, full TU files in address order, and a report per the worker brief. Prefer completing whole TUs (all functions, data and CONST layout) over partial coverage of many.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
