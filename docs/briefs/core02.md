# Matching lane `core02`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core02/` and `build/core02/` (set `$env:MDK_SCRATCH='build/core02'`).

Accepted state exists now: `src/` (published TUs), `src/include/*.h` shared headers (use them; extend only in your lane copy and report proposed header additions), `recovery.json`. Callees already accepted bind automatically.

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries/names are proposals — confirm or correct with evidence):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| col_lut | - | 00407f00 | 004082e2 | 9 | 994 | medium | Colour tree diagnostics matched in DOS after col_lut.c frame 15090. Stem tentative. |
| error | - | 0040fd20 | 0040febc | 2 | 412 | medium | ERR_M1 and ERR_M2. Caller 40a320. Both routines move together in 3DFX. |
| pause | - | 0042d220 | 0042d3cd | 3 | 429 | medium | PAUSED literal and three routines between fills. |
| ray_test | - | 0042de60 | 0042e059 | 1 | 505 | low | Geometry routine called by findhit and interbsp. |
| state_scale | - | 00433940 | 00433b49 | 5 | 505 | low | State copy pair and float controls with shared callers in fall and stream. Switch before 433aec. |

Goal: whole TUs (all functions, CONST/_DATA/_BSS layout) STRICT with readable genuine source; report per the worker brief, including a promote dry-run with `--imply --placements`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
