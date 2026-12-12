# Continue lane `render08`: second pass (gpt-6.3-astra)

Read `D:\Prog\mdk_recon\docs\worker_brief.md` first. A first-pass worker (gpt-6.2-sol) left its state in
`candidates/render08/`: REPORT.md, per-function results, the candidate TU sources and receipts. Its dry run passed
3343 of 6655 bytes. Read its report for what is STRICT, DIFF or blocked.
Continue in the same lane directories (`candidates/render08/`, `build/render08/`, `$env:MDK_SCRATCH='build/render08'`) and keep every
passing function passing. Goal: whole TUs (all functions, CONST/_DATA/_BSS) STRICT with readable, genuine source.
- Register and stack residue: use the allocator tracer (docs/codegen_rules.md, research/stackslots/REPORT.md).
- Names and types: research/mac/pc_names.csv and the PS1 types.
- Verifier or boundary limits: record them precisely and move on (do not work around them). Known limits are in
  docs/briefs/infra5_pending.md.
- Keep context small: bounded reads, bulky output to build/.
- Checkpoint REPORT.md as you go. Work as long as you make progress.
- End with the whole-TU dry run (`--imply --placements`) and `YIELD: <dry-run STRICT functions>/<total> functions, <bytes>/<total> bytes`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
