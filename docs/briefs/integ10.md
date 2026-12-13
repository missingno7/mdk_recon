# Integration round 10: movie player library (designated integrator, canonical write access)

Accepted: 1008 STRICT. D31 is accepted (docs/decisions.md). Input: build/movie02 (REPORT.md, D31.md,
functions.csv, dryrun.json, replay.py) and candidates/movie01; the msvc42 gate is committed.

1. Apply D31 through tools/funcmap.py only: provenance `third-party-mve`, 63 entries, 7,584 B. Use
   `promote --repin-inventory`, and add the subtotal line to tools/status.py and tools/readme.py.
2. Choose one object split from the two that reproduce all 51 player contributions. Use evidence; if they're
   equivalent, take the simpler one and record the other as an open alternative. Put the source under
   src/<dir>/ with the name evidence supports (say which). Publish the 44 STRICT bodies in one `promote.py
   --batch`. Review every implied binding.
3. If cheap, try the 7 differing eligible bodies (a bounded attempt, no more than a third of your effort); leave
   the 12 boundary-held entries alone.

Run test_gate, verify.py, symbols.py check, funcmap --check, status.py and readme.py. No commits.
Report: build/integ10/REPORT.md.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
