# Evidence-guided choice files, round 2 (matching lane, medium; D33)

Round 1 (research/choice1) solved 2 of 10 structural near-misses with reasoning-written choice sidecars. Round 2
writes every alternative from **evidence**, not guesses. Original names are in source (ba9a069).

Evidence per function: research/evidence1/matrix.csv and plan.csv. The sources:
- **Demo structure:** research/demo2/structure.csv and correspondence.csv (260 pairs). Demo profile: Watcom 10.6
  `-bt=dos -mf -s -5r -d2 -of -fpi87`.
- **Mac PPC bodies:** research/mac (pc_names.csv, compare.csv, tracebacks.csv). The PPC code is the same source
  under another compiler; use it for evaluation order, dead tests (the D25 precedent), temporaries and loop shape.
- **PS1 MAIN.SYM:** line tables, giving statement count and order (research/ps1/lines.json), plus locals.
- **Our results:** research/permtool3/rows.csv (residue class), research/choice1 and research/ps1loc1 (what
  was tried).

Targets: the structural (insert/delete) and reorder near-misses under about 1.5 KB, sorted by evidence score from
matrix.csv. Skip the large functions research/ps1loc1 already worked on.

Ownership:
- write: candidates/choice2/ and build/choice2/ (cleaned with `tools/permute.py --clean`);
- canonical files are read-only; no commits.

**For each target:**
- Collect each source's statement-level facts first, in a short evidence note in the sidecar's comment field.
- Every alternative must cite the fact it comes from.
- Enumerate with permuter v3.
- Where a demo pair exists, also check the candidate with the demo profile.
- At most 2 sidecar rounds per target, about 15 minutes. Never resubmit identical sidecars.

Natural C only. Keep minimal diffs and replay receipts for exact matches. Watch `__LINE__`: don't add or remove
lines in TUs with asserts unless you replay the peers.

Final answer: `STATUS:` plus ≤12 lines: per-target retail before→after, which evidence source produced each win,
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
