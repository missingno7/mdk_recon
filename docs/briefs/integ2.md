# Integration round 2: publish everything the round-4 rules accept (you are the designated integrator)

Same authorization and constraints as round 1 (read `docs/briefs/integ1.md` for the list; no commits; no tool
edits — report tool problems). Read `build/infra/REPORT.md` (round 4) and `build/infra/r4/{summary.json,
functions.csv,obligations.json}`: a combined dry replay predicts +246 STRICT (66 closed, 180 pending-binding):
108 from canonical src/ TUs re-promoted under the new data-segment rule, 138 from wave-1 lanes
`candidates/{core01,core04,core05,core07,core14,core16,core19,core20}`.

1. Re-promote existing canonical TUs to pick up newly provable functions (never lose an accepted one).
2. For each wave-1 lane TU: source review exactly as in round 1 (authenticity, DB names, shared headers in
   src/include — move shared types there, dedupe; game structs pack(1); assert lines), then publish new TUs to
   `src/<dir>/<file>.c` (dir from path evidence; for TUs without a path string use research/tumap's proposal
   and record it as inferred in a header comment of the file).
3. Review each data-segment placement and same-object callee hypothesis the dry run relies on before publishing
   (obligations.json); reject any that look like steering.
4. Merge lane attempt logs (`tools/notes.py merge`), run verify, symbols check, progress; write
   `build/integ2/REPORT.md` with per-TU results and anything rejected and why.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
