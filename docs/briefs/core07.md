# Matching lane `core07`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core07/` and `build/core07/` (set `$env:MDK_SCRATCH='build/core07'`).

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries and names are proposals — confirm or correct them with evidence, report corrections):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| derivs | - | 0040a790 | 0040a9d9 | 4 | 585 | medium | Four interpolation routines match PS1 DERIVS count and alphabetical slot. Different sibling shift from demo. |
| loading | - | 00422a10 | 00422bf3 | 3 | 483 | medium | Progress renderer and two callers. Pointer from mdkinit. |
| optmouse | - | 00429d40 | 0042a8d5 | 9 | 2949 | high | popt mouse bindings and CONST. |
| xform3d | - | 0046da10 | 0046e30c | 17 | 2300 | medium | Projection and matrix family around PS1 xform series. |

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
