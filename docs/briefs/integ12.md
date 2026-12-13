# Integrate movie03 + D36 boundary corrections + D37 runtime ledger (designated integrator, after integ11)

You are the only canonical writer. Do the parts in order, verifying after each.

**A. movie03 (3 STRICT, 680 B).**
- Install candidates/movie03/mve_player.c as src/movie/mve_player.c. Replay it against the current ledger: it
  was dry-run before integ11 changed the base.
- Publish the 3 new claims (timer 004867e0, presentation, gradient; see docs/integration/movie03/REPORT.md).
- All other claims must replay.

**B. D36 (docs/integration/movie03/D36.md, accepted by the supervisor on its secondary-build evidence).**
Apply the inventory corrections through the existing tools (tools/review_inventory.py, funcmap):
- merge the two false splits: [00487720,004877ef) and [00487970,00487ba4) with its dispatch data;
- assign the two embedded dispatch tails to their readers;
- record the three small functions in the unknown spans;
- leave eligibility unchanged for the independent held starts.
Each change carries its D36 justification. Run funcmap --check. Totals must change only by the documented
inventory deltas: report the old and new denominator.

**C. D37 (docs/integration/lib1/D37.md, accepted).**
- Implement the separate `runtime-library` ledger collection with fresh extraction and replay on every verify,
  status and README run, loss guards, and negative tests (build/lib1 has the scripts, controls and checks to
  port).
- Publish the 306 entries that pass. Keep the 3 open ones RELOC_NORMALIZED.
- The game numerator and denominator stay unchanged. README and status show a separate runtime subtotal.
- Then evaluate BEGTEXT and `_NULL` for D32 segment certificates through tools/objcert.py's reviewed path. Issue
  them only if every rule holds.

Write the decision texts for me in build/integ12/D36.md and build/integ12/D37.md, finalised with the numbers
actually applied.

**Checks:** run test_gate, test_idata, verify.py (with certificates), symbols.py check, funcmap --check,
status.py and readme.py.

You may edit src/movie/mve_player.c, recovery.json, config/functions.json and config/symbols.json (D36 and
statuses only), tools/ (new runtime ledger code, tests, objcert reviewed list) and README.md. No commits.

Report: build/integ12/REPORT.md.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
