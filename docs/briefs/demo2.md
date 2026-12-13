# Use the unoptimised Aug-1996 DOS demo as a source-structure guide (research lane, medium)

research/demo/: CDZone47's MDKDEMO.EXE is an unoptimised, debug-style Watcom DOS/4GW build without symbols.
Only 89 of 574 demo functions have a retail correspondence (34 high, 32 medium, 23 low); 485 are
unresolved. When it was mapped we had about 18 STRICT functions; now we have 1,060 with canonical source.
Unoptimised code follows statement order and every expression literally, so it is the best evidence for
the source structure of our 48 "insert/delete" near-misses (research/permtool3/rows.csv) and the large leftovers
(build/tu_coverage.csv).

Ownership:
- write: research/demo2/ (REPORT.md, correspondence.csv, structure.csv) and build/demo2/ (scratch; short paths;
  delete per-compile directories);
- read-only everywhere else.

No commits. Don't run the demo or any extracted program. Mac/PS1 extraction scripts are read-only.

**Tasks:**
1. **Find the demo's compiler profile.** Watcom version and flags that reproduce demo functions from our
   canonical source; start with 10.x or 11.0 DOS flat `-mf -3r/-5r` with `-od`, `-d2` or `-d1`, and research/demo
   probes. Report how many accepted retail functions compile to byte-equal or near-equal demo bodies, allowing
   for 1996 source differences.
2. **Extend the correspondence** to as many of the 574 demo functions as evidence allows: compiled-source
   similarity, call graph, strings and constants. Write a new correspondence.csv with confidence and evidence.
3. **For each structural near-miss and leftover function** with a demo counterpart, compare the demo's
   statement structure against our canonical source:
   - missing or extra computations;
   - branch and loop shape;
   - temporaries;
   - order of evaluation;
   - inlined helpers or macros visible as repeated sequences.

   structure.csv: function, retail VA, demo VA, finding, a concrete source suggestion. These become inputs to
   permuter choice files (docs/permuter_draft.md, scoped choice sidecar).
4. **Verify suggestions:** for up to 10 of the strongest, apply the suggestion to a scratch copy, compile it
   with the retail profile, and report the score change and any exact match (no publication).

Final answer: `STATUS:` plus ≤12 lines including correspondence before→after and
`YIELD: <exact retail matches from verified suggestions>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
