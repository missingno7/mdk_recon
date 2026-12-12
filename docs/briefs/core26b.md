# Continue lane `core26` (fall_3d) — second pass

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first. A first-pass worker (gpt-6.2-sol) left its state in
`candidates/core26/` (REPORT.md, per-function results, the TU source, receipts): 6 of 32 functions STRICT in the dry run (660 of 14,950 bytes); read its report for what is written, DIFF or missing.
Continue in the same lane directories (`candidates/core26/`, `build/core26/`, `$env:MDK_SCRATCH='build/core26'`),
keeping every passing function passing. Write the remaining functions in address order, complete the CONST
pool, then work the DIFFs (allocator tracer for register/stack residue, docs/codegen_rules.md). Names/types:
`research/mac/pc_names.csv`, PS1 types. Keep context small (bounded reads, bulky output to build/). Checkpoint
REPORT.md and results.csv as you go; work as long as you make progress. End with the dry-run over the whole TU and
`YIELD: <dry-run STRICT functions>/<total> functions, <bytes>/<total> bytes`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
