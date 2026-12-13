# Three narrow blocker experiments (from research/blockers1/REPORT.md "Three bounded experiments")

Run the three experiments exactly as the report scopes them, in this order. Keep each one's build budget and
stop rule: (3) the shared cross-product helper, (2) STREAM_DrawClippedTri's second clipping index, (1) the
arena_name SPANS lifetime.

Rules:
- Start from the canonical src/ TU. Keep the path, the peer set and the profile fixed, and check the named
  controls plus every accepted peer after each build.
- Natural C only, no steering.
- If (3) confirms its signature in both pilots, replay it across the other four owners.

Your ownership:
- write: candidates/exp1/ (sources, REPORT.md, results.csv) and build/exp1/ (scratch);
- don't touch canonical files; no commits.

A permuter job (mdk-perm4) is running on the small near-misses; don't target the functions in its queue
(research/perm4/queue.csv once it exists). Final answer: `STATUS:` plus ≤12 lines including per-experiment verdict
(confirmed / falsified / inconclusive), STRICT count, and `YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
