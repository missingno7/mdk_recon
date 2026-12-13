# Permuter v4: guide search with the WCC386 allocator model (tool lane, medium)

research/regalloc1/model.py and REPORT.md: given compiler IR, the model reproduces held-out WCC386 11.0
decisions (361/361 registers, 35/35 homes, 160/160 scratch, 1,203/1,203 scheduling). It predicted the
find_jump_set_ fix. Another lane (mdk-regmatch1) is using and possibly extending model.py right now. Import it
read-only through its public functions; don't edit it. If you need changes, wrap them in your own adapter.

Ownership:
- write: tools/permute*.py, a new tools/permute_model.py, tools/test_permute.py, docs/permuter_draft.md, and
  scratch build/pm4/ (cleaned at the end);
- read everything else.

No canonical edits, no commits.

**Tasks:**
1. A **decision-divergence scorer**: for a candidate object, find the first allocator, home, scratch or
   scheduler decision that differs from the oracle's, and score lexicographically (first divergence position,
   then byte distance).
2. **Targeted proposals:** map the divergent decision back to source variables and statements, and propose
   only edits predicted to flip it:
   - lifetime extension or shortening (move a read or write earlier or later);
   - declaration or first-use order for ties;
   - temporary introduction or removal for scratch rotation.
   Use v3's enumeration and choice-sidecar machinery.
3. **Validation:**
   - rediscover find_jump_set_ from its pre-fix source (git show ed969a3^:src/main/tr_alops.c) in fewer compiles
     than v3;
   - then run 45 minutes over the register and stack families in research/blockers1/blockers.csv, skipping any
     function listed in candidates/regmatch1/results.csv once that file exists;
   - keep exact matches with receipts.
   Bounded disk output, as in v3.

Final: `STATUS:` plus ≤10 lines, including compiles-to-match before→after and `YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
