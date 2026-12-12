# Matching lane `core20`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core20/` and `build/core20/` (set `$env:MDK_SCRATCH='build/core20'`).

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries and names are proposals — confirm or correct them with evidence, report corrections):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| cyl_coll | - | 004093e0 | 0040a2d0 | 7 | 3824 | medium | BSP collision recursion and pushout helpers. No fill before unrelated diagnostics. |
| findhit | - | 004144c0 | 004148a8 | 2 | 1000 | medium | PS1 find_hit and geometry. Two functions between fills. |
| strikean | - | 004398f0 | 0043a036 | 2 | 1862 | high | PS1 airstrike and X_STRIK resources. Tail called by first. |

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
