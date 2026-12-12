# Matching lane `core08`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core08/` and `build/core08/` (set `$env:MDK_SCRATCH='build/core08'`).

Accepted state exists now: `src/` (published TUs), `src/include/*.h` shared headers (use them; extend only in your lane copy and report proposed header additions), `recovery.json`. Callees already accepted bind automatically.

## Assignment
Reconstruct these proposed TUs of MDKD3D.EXE (from `research/tumap/tus.csv`; boundaries/names are proposals — confirm or correct with evidence):

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| optsound | - | 0042bb40 | 0042c006 | 7 | 1222 | medium | SND controls and OPTSONG. Clean adjacency after save. Distinct BSS and a change of MDK95 displacement. |
| setupob | ../mdksrc/share/setupob.c | 00430cf0 | 00431088 | 2 | 920 | high | PS1 setup pair and DOS setupob.c. |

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
