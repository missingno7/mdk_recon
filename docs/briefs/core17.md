# Matching lane `core17`

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core17/` and `build/core17/` (set `$env:MDK_SCRATCH='build/core17'`).

## Assignment
Complete two partially accepted TUs. Start from the canonical `src/main/main.c` (only `rndint` accepted; the rest of the main object, including the WinMain at 0040272C, is unreconstructed) and `src/share/gifread.c` (only `gif_get_code` accepted; `gif_read` differs by 12 stack displacement bytes; `gif_load` is a held boundary). Copy them to your lane, extend/fix, and keep every accepted function STRICT (promote refuses losses).

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| main | - | 00401cb8 | 00402b3b | 9 | 3715 | high | WinMain candidate 40272c called by 47c2e6. DOS main family and psnd tail rndint. Table at 401c80. |
| gifread | ../mdksrc/share/gifread.c | 0041f630 | 00420032 | 3 | 2562 | high | pgif three functions including early helper and unreferenced tail. |

Notes: WinMain has a non-register ABI (stdcall/cdecl-like via the runtime); check the OMF external spelling and record ABI evidence. Report per the worker brief, including a promote dry-run with `--imply --placements`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
