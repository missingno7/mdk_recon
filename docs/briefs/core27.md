# Matching lane `core27` (large gameplay TU)

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first and follow it exactly. Your lane directories: `candidates/core27/` and `build/core27/` (set `$env:MDK_SCRATCH='build/core27'`).

Accepted state: `src/`, `src/include/*.h` (extend only in your lane copy, report proposals), `recovery.json`. Names and prototypes: `research/mac/pc_names.csv` (Mac originals with argument types) and the PS1 SYM types (`research/ps1/types.json`, `research/crosswalk/structs.json`). Allocator tracer for register/stack residue (docs/codegen_rules.md).

Keep your context small: read in bounded ranges, prefer summary output, write bulky disassembly to build/ and grep it.

This TU is large: work function by function in address order, keep the whole TU compiling, and checkpoint `candidates/<lane>/REPORT.md` and per-function results as you go so a follow-up worker can resume. Stop at a natural point when the remaining functions are DIFF with non-trivial residue; do not spend long on one function.

## Assignment

| TU | path | first VA | end VA | functions | bytes | confidence | evidence |
|---|---|---|---|---|---|---|---|
| traverse | ../mdksrc/main/traverse.c | 00417450 | 0041f49a | 59 | 32818 | medium | Distance trio moves with calc_camera. PS1 sequence through sniper bullets. Last routine called by traversal. Start may be 4174d0. |

Report per the worker brief, including a promote dry-run with `--imply --placements`, a per-function residue class list for what is left, and a final line `YIELD: <dry-run STRICT functions>/<total> functions, <bytes>/<total> bytes`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
