# Near-miss round 2, lane a (matching lane, high)

**Targets:** research/strict5/round2_a.txt (columns: va, name, TU, size, old diff_bytes, family). The two
lane-2 lists cover disjoint TUs; edit only candidates for TUs in your list.

Round 1 (research/small1/REPORT.md, results.csv) already tried these with permuter v4 + the allocator model and
got 3 of 40. Read its per-target notes first, and don't repeat failed trials.

**New tools since round 1:**
- tools/wcctrace.py: debugger trace of WCC386's real allocator and scheduler decisions, with source names and
  why each register lost. See research/wcctrace1/REPORT.md.
- tools/semdiff.py: register-blind operand diff. Run it first: a field, immediate or global difference is a
  source bug to fix before any allocation work (see research/wcctrace1/semdiff.csv and leads.json).
- tools/asmshapes.py: enumerate the instruction shapes a construct family can produce, to decide whether the
  original's shape is reachable and from which construct (for structural residue).
- research/regalloc1/model.py trace_first and the permuter v4 `--model` mode.

**Per target, smallest first:**
1. Re-measure fresh with tools/try.py.
2. Run semdiff and fix any genuine operand bugs.
3. Check the Mac and PS1 evidence (research/evidence1/matrix.csv; D33 evidence first).
4. Classify the residue:
   - allocation: use wcctrace to find the deciding conflict, savings or tie, then name a natural source change
     with a predicted effect;
   - structural: use asmshapes to find a construct family that reaches the shape;
   - data or binding: record it and move on.
5. Run a guided permuter v4 search, about 15 minutes of CPU at most per target (worker pool at about 75% of the
   CPUs).
6. Rebuild the full TU with peers protected.

**Source rules:**
- Natural C only. No volatile, dummy locals, padding externs or invisible statements (D25a, D41; the lemmings95
  numbering-shift tools are not allowed).
- A dummy-local probe may only localise a tie in scratch. The real fix must be an ordinary construct, and you
  must say whether evidence supports it.
- Watch `__LINE__` in files with asserts.

Ownership:
- write: candidates/round2a/ (diffs, full-TU receipts, REPORT.md, results.csv with the residue class and
  what was tried) and build/r2a/ (scratch, short path, bounded, cleaned at the end);
- canonical files are read-only, no commits.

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
