# Integration round 7: publish the high-lane gains (designated integrator, canonical write access)

Same authorization as integ4-6. You are the single integrator. Accepted: 855 STRICT (843 game + 12 asm).
Use `promote.py --batch`. No commits.

Inputs (each candidates/<lane>/ has REPORT.md, results.csv, source, placements and dry-run receipts):

| Lane | TU | Expected gain |
|---|---|---|
| core23d | tr_alops | +12 functions, 5,806 B; CONST re-proved |
| core26d | fall_3d | +2 (FALL3D_Init, FALL3D_HandleRadar), 3,320 B; 7 implied bindings plus external ownership to review |
| core28d | tr_damp | +1 (damp_move), 2,048 B; `sniper_forceout` body matches but has an unowned CODE prefix: review the prefix ownership |
| core25d | tr_alien | +1 (draw_blit_alien), 940 B |
| core22d | chunks | +11, 5,160 B, but promotion rejects the changed `_BSS` obligation at 004d3a50 (all original sites kept, 17 more witnesses); a staged subset passes with +6 |

Tool change allowed, in tools/ with tests: extend D27 supersession to `_BSS` with the BSS analogue of its
conditions:
- every old claim replays unchanged;
- the new record covers the entire old interval and keeps every proven incoming site at its VA;
- non-overlap holds;
- BSS has no content, so size and alignment must be consistent with the image's uninitialised layout (the
  DGROUP BSS extent), and no other contribution may claim that interval.

Add negative controls: shrinkage, a lost site, overlap. Write suggested decision text.

Review as before:
- source authenticity, headers (src/include) and pack(1);
- Mac names where supported;
- every implied binding, data placement, and quarantined or excluded peer.

Reject steering. Run test_gate, verify.py, symbols.py check, funcmap --check and status.py before and after.
Then run `python tools/readme.py` to refresh the README progress.

Report: build/integ7/REPORT.md, with per-TU results, rejected items and the open proof items.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
