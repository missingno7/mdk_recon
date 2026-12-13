# Integration round 8: publish the small-TU lane gains (designated integrator, canonical write access)

Same authorization as integ4-7 (build/integ7/REPORT.md). Accepted: 882 STRICT. Use `promote.py --batch`. No commits.

Inputs (each lane has REPORT.md, results.csv, a per-TU source, placements, dry runs and audit.py):

| Lane | Gain | Files |
|---|---|---|
| candidates/mixA | +21 functions, 10,354 B | 7 TUs: options and main area, all three `input` functions |
| candidates/mixB | +12, 1,893 B | timer 6 (already STRICT in canonical control, only unclaimed), winsound 4, winkeys 1, gfx_rect 1; also 19 RELOC_NORMALIZED there are proof work: resolve what the rules allow |
| candidates/mixD | +4, 1,044 B | cyl_coll 2, savegame 1, endlev 1; review the cyl_pt_in_tri_ and _tumbleMatrices bindings |

Also review `sniper_forceout` (tr_damp, candidates/core28d): its body is byte-equal, but an unowned CODE prefix
blocks it. Settle that prefix's ownership with evidence under the existing rules, or leave it held with a
one-line reason.

Same review as before:
- source authenticity, src/include headers, pack(1), Mac names where supported;
- every implied binding, data placement and excluded peer.

Reject steering. Run test_gate, verify.py, symbols.py check, funcmap --check and status.py before and after,
then `python tools/readme.py`. Report: build/integ8/REPORT.md, with per-TU results, rejected items and open proof
items, including a short ranked list of the shared blockers you saw across these lanes.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
