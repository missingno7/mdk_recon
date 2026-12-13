# Blocker census over the remaining 160 KB (read-only analysis, one lane)

Accepted: 1,052 STRICT. Remaining unmatched eligible bytes per TU: build/tu_coverage.csv (traverse 21.8 KB,
tr_damp 21.6, stream 16.3, tr_alien 10.6, tr_bull 6.5, tr_alops 5.7, fall_3d 5.1, chunks 4.5, ...). These TUs have
each had 2-4 LLM passes. More passes yield little ($4-6 for 0-1 KB). We need to find shared causes.

Read the lane reports (candidates/*/REPORT.md, build/integ*/REPORT.md, docs/integration/*.md, research/align,
research/stackslots, research/helpers, docs/questions.md). Write: research/blockers1/ only (REPORT.md,
blockers.csv). Don't edit anything else. No commits.

**Tasks:**
1. Classify every remaining DIFF function (≥ 64 differing bytes or not yet attempted) by its residue family:
   - register allocation;
   - stack-slot home order;
   - label alignment;
   - a missing or misdeclared shared helper or macro;
   - a struct or type layout;
   - data placement or binding;
   - compiler flags or profile;
   - not yet attempted (the source is a stub);
   - other.

   Base each class on the reports' concrete evidence, or on a fresh compile of the canonical or lane source with
   tools/cc.py where a report is missing. blockers.csv: va, name, TU, size, family, evidence pointer.
2. Rank families by the bytes they hold, and for the top 3 propose one narrowly scoped experiment each: a
   hypothesis, a falsifier, which functions it would unlock and an estimated cost. Name controls that pass today.
3. Note functions that look like a cheap win, i.e. an earlier lane got within a few bytes and nobody followed up.

Effort: medium. Keep it to analysis; don't attempt matching.
Final answer: `STATUS:` line plus ≤12 lines with the ranked family table (bytes).
