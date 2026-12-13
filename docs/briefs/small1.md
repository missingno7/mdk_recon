# Near-miss sweep with permuter v4 + allocator model (matching lane, medium)

research/strict5/small_targets.txt lists 40 unmatched functions (23,042 B) with 1–32 differing bytes (from
research/blockers1; re-measure each fresh first). Families are mostly register allocation and stack-slot home
order.

**Tools:**
- tools/permute.py with `--model` (permuter v4: allocator-model scoring and targeted proposals; see
  docs/permuter_draft.md and research/permtool4/REPORT.md);
- research/regalloc1/model.py `trace_first()` (first divergent decision);
- research/regalloc1/REPORT.md and regmatch1/ (what worked: find_jump_set_ and bullet_trace_airstrike_target_
  were fixed by moving one read or assignment to change a lifetime or tie).

Evidence first (D33): check the Mac and PS1 hints in research/evidence1/matrix.csv for each target before
searching.

Ownership:
- write: candidates/small1/ (diffs, receipts, REPORT.md, results.csv) and build/s1/ (scratch, short path,
  bounded disk; use `--clean`);
- canonical files are read-only, no commits.

Don't touch the 16 functions in research/strict5/zero_targets.txt: another lane owns them.

**Loop, smallest first:**
1. Re-measure the target.
2. Run trace_first.
3. Make the evidence-informed or model-targeted edit.
4. Run the permuter v4 guided search, with a budget of about 15 minutes of CPU per target. Use the worker pool
   at about 75% of the CPUs.
5. Rebuild the full TU with peers protected.

The source must stay natural C: no steering constructs without evidence (see the D25a precedent). Watch
`__LINE__` in files with asserts. Keep a diff plus a full-TU receipt for every STRICT hit.

Final: `STATUS:` plus ≤10 lines, ending with `YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
