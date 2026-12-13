# Recover inlined helpers and macros from PS1 line tables (evidence lane, medium; D33)

research/blockers1 attributes about 18 KB to a missing or wrong shared helper or macro. PS1 MAIN.SYM line
records (research/ps1 lines.json, sourcefiles.json, units.json) name the source file of each instruction range.
Line events that point into **header files** in the middle of a function body reveal inlined helpers or macros:
the header, the line span, the call sites, and how many times each is used.

Ownership:
- write: research/inline1/ (REPORT.md, inlines.csv) and candidates/inline1/ (header and source candidates);
  scratch build/inline1/ (cleaned);
- canonical files are read-only, no commits.

**Tasks:**
1. Extract every header-file line range inside a function body. Group them by header and line span: one group
   is one inline function or macro body. List which PC functions they correspond to (crosswalk / evidence1
   matrix) and whether our source has an equivalent helper.
2. For each recovered helper: its likely name (Mac tracebacks sometimes keep non-inlined copies; check
   research/mac for same-named small functions), its signature from the PS1 types, and its body shape from the
   PS1 code (MIPS).
3. Candidates: write or adjust the helper in a candidate header, as `__inline` or a macro (which one must follow
   the evidence), apply it to all call sites in one TU first, and compile in the full TU, peers protected.
   Measure every function in the TU, since one helper fix can flip several. Then extend to other TUs.
4. Keep diffs and receipts for exact matches. Watch `__LINE__`.

Final: `STATUS:` plus ≤10 lines: helpers recovered, call sites, functions improved or exact,
`YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
