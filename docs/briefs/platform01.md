# Matching lane `platform01`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/platform01/` and `build/platform01/` (set `$env:MDK_SCRATCH='build/platform01'`).

Accepted state exists now: `src/` (published TUs), `src/include/*.h` shared headers (use them; extend only in your lane copy and report proposed header additions), `recovery.json`. Callees already accepted bind automatically.

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries/names are proposals — confirm or correct with evidence):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| winkeys | - | 0046e310 | 0046e4a4 | 2 | 404 | medium | Window procedure and keyboard callers. Key state data. |
| wininput | - | 0046e4b0 | 0046ec65 | 7 | 1973 | medium | DirectInput and mouse failure strings with polling wrappers. |
| winsound | - | 0046ec70 | 0046f433 | 23 | 1987 | medium | SoundInit and dsb diagnostics. Most bodies differ in both siblings. |
| wintime | - | 0046f440 | 0046f453 | 1 | 19 | high | timeGetTime wrapper used by frame timer. |
| window | - | 0046fc10 | 004701cb | 9 | 1467 | medium | Window procedure, instance init and shutdown. D3D Init failed in 470100. |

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
