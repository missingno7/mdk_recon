# Infrastructure round 4: close the systemic gap between candidate STRICT and accepted STRICT

Integration round 1 (read `build/integ1/REPORT.md`, `build/integ1/functions.csv`) published only 65 of ~209
functions that are STRICT with lane fixtures. Causes identified there; fix them with principled, documented proof
rules (docs/verification.md), each with a test and a known-failing control in `tools/test_gate.py`. Ownership:
`tools/` (not psxsym/psxiso), `docs/verification.md`, scratch `build/infra/`. You may write `config/symbols.json`
only through tools/symbols.py commands you add/run, and only for item 4. Do not touch src/, recovery.json,
config/functions.json, candidates/, research/.

1. Same-object data segments (the biggest blocker: string literals and constants). A candidate object's own
   CONST / CONST2 / _DATA segment may be PLACED at a base implied consistently by all of its fixups into that
   segment, if (a) every fixup into the segment implies the same base, (b) the segment's complete bytes (with its own
   fixups resolved) equal the oracle bytes at that base, (c) the placed range lies in DGROUP and does not overlap
   any other accepted object's placed segment, (d) the placement is recorded in the ledger as a data obligation
   re-proved by verify. Such a placement proves content and counts as closed. _BSS: base implied consistently by all
   fixups, range inside .bss, non-overlapping, recorded — but zero bytes cannot prove content, so references into
   _BSS count as pending-binding unless the BSS layout is additionally predicted by the data layout model
   (`research/datalayout/layout_model.py`) — evaluate whether integrating that model as a proof of BSS order is
   sound; implement only if sound, else report.
2. Same-object callees that are not STRICT themselves: allow a reviewed placement manifest to place a same-TU
   public at its inventory function start as a `hypothesis` binding (never inside another function; extent need not
   match) so that its callers can be STRICT pending-binding. Record it; upgrade to matched when the callee matches.
3. Fix the two test_gate tests that broke after the first publication (they combine live symbols with an empty
   ledger) — tests must be hermetic (temp DB/ledger), and pass both with empty and populated live state.
4. Runtime helper identities: 004797C0 carries label `round` but the bytes are the Watcom runtime `__CHP`
   (x87 control word, FRNDINT; see research/toolchain/REPORT.md, research/demo/REPORT.md). Implement the ABI
   override/identity mechanism the gate asked for ("register an ABI override first for __CHP") and correct the
   DB record (label → lib with alias), plus scan for any other runtime helpers emitted implicitly by the compiler
   (__CHP, __CHK, __U8D, __I8D, __FD*, _fltused_, etc.) that need the same treatment. symbols.py needs a reviewed
   way to change a record's status/name with history kept (`symbols.py amend`).
5. Re-run the integ1 candidate set (src/ files are canonical; also `candidates/*/` for wave-1 lanes core01, core04,
   core05, core07, core14, core16, core19, core20 read-only) through dry-run promote with the new rules and report
   how many additional functions would become STRICT closed / pending-binding. Do not publish.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
