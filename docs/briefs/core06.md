# Matching lane `core06`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core06/` and `build/core06/` (set `$env:MDK_SCRATCH='build/core06'`).

Accepted state exists now: `src/` (published TUs), `src/include/*.h` shared headers (use them; extend only in your lane copy and report proposed header additions), `recovery.json`. Callees already accepted bind automatically.

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries/names are proposals — confirm or correct with evidence):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| tr_pick | - | 0046c440 | 0046da06 | 15 | 5526 | high | Empty entry plausibly ReadNPickups. PS1 pickup controls through cow drop and DOS tr_pick. |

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
