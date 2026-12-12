# Integration round 4: publish everything the round-5 rules accept (designated integrator)

Same authorization and constraints as rounds 1-3 (docs/briefs/integ1.md; build/integ3/REPORT.md). No tool
edits, no commits. New: rules D15-D20 (docs/decisions.md) and `promote.py --batch` group publication (D19). Use
batches: one reviewed manifest per compatible TU group, never 50 serial publishes. Accepted state: 434 STRICT /
75 TUs.

Inputs, in priority order of cheap accepted bytes:
1. `build/infra/batch5.json`: five canonical TUs re-proved under the new rules (+40 functions, +15.8 KB dry),
   plus the P0 replay groups and keys (build/infra/REPORT5.md, gains5.csv: +46 functions / 20,274 B; keys
   +10 / 3,909 B). Reconcile the cross-lane symbol conflicts that REPORT5 lists first.
2. Lean lanes (each candidates/<lane>/ has REPORT.md, results.csv, placements and a dry-run receipt):
   - core12 (savegame completion)
   - core18 (options)
   - core15b (endlev)
   - core22 (chunks)
   - core23 (tr_alops, new TU)
3. Wave-3 lanes and second passes:
   - render02 (full TU), render03, render04, render05, render06, render07, render08, render09
   - core24 (tr_bull), core25 (tr_alien), core26 (fall_3d), core27 (traverse), core28 (tr_damp), core29 (stream)
4. `research/helpers/patches/core07-xform3d-isolate.patch` (+5 functions, 320 B in xform3d): review for
   authenticity and apply if it promotes.

Same source review as before: authenticity, shared headers in src/include (dedupe; the new gameplay TUs bring
many struct definitions — consolidate into the PS1-named headers), pack(1), assert lines, and inferred-path
header comments. Use Mac names for newly published functions, recording the replaced DB names. Review every data
placement, quarantined DIFF peer (D15), self-edge (D16) and callee hypothesis; reject steering. Exclusions:
WinMain (Q1/D14) and movie01 (Q8). Use `python tools/status.py` for the before/after summary.

Report in `build/integ4/REPORT.md`, with per-TU results, rejected items and reasons, and the list of DIFF
functions suitable for the permuter (VA, residue class).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
