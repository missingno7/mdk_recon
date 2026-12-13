# Finish the MVE movie player (matching lane, medium)

State (build/integ10/REPORT.md, docs/integration/movie02.md): 44 of 63 MVE player functions are STRICT under
the msvc42 profile (D31). 7 eligible bodies still differ (the movie timer has a single opcode that depends on
overlapping suffixes), and 12 entries are held under boundary review (004877b4, 00487980, the two dispatch tails,
the four gap bodies).

Ownership:
- write: candidates/movie03/ and build/movie03/ (cleaned);
- canonical files are read-only, no commits.

**Tasks:**
1. Match the 7 differing bodies:
   - use the pinned MSVC 4.2 profile;
   - try per-function flag variants (/Oy, /Ob1, /Gs, /G5) only with evidence of different flags per object;
   - follow evidence: strings and the MVE format.
2. For the 12 held entries, write a boundary review per entry: evidence for the start and end, and ownership
   of gaps. Use build/movie02/D31.md and the D28/D30 style. Propose inventory corrections in
   build/movie03/D36.md for my review.
3. Run a dry-run publication of any new STRICT bodies.

Final: `STATUS:` plus ≤8 lines and `YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
