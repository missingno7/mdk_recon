# Proof closure: pending-binding and RELOC_NORMALIZED (designated integrator, canonical write access)

Accepted: 1,057 STRICT. Of the game ones, 265 are closed and 698 are pending-binding (tools/progress.py). There
are 10 RELOC_NORMALIZED (3.7 KB). Rules: D15-D20, D27/D27a, D29 (docs/decisions.md). Prior notes:
build/integ8/REPORT.md ("Ranked shared blockers": repeated initialised data plus displaced sites; DirectInput and
DirectDraw initialisation) and build/integ8/proof.json.

A permuter tool lane (mdk-permtool3) is editing tools/permute*.py. Don't touch those files. Queue 5 uses
build/perm5; leave it alone.

**Goal:** convert pending-binding to closed, and RELOC_NORMALIZED to STRICT, where the existing rules allow it. No
rule changes without a written proposal (build/proof1/D32.md) for my review.

1. Census: list every hypothesis binding that pending-binding functions depend on (symbol, kind, which
   functions, why it's still a hypothesis), and rank by functions unlocked per binding. Write
   build/proof1/bindings.csv.
2. Close bindings with independent evidence:
   - unique data contributions (D27);
   - initialised-data matches;
   - cross-references from already closed functions;
   - Mac PPC symbol names where an existing decision covers them;
   - DWARF is not a witness (D24).
   Apply only through the tools (symbols.py and promote), in batches, with full replay.
3. The 10 RELOC_NORMALIZED: resolve what the rules allow. For the 8 held by ambiguous initialised data, try
   recovering the DirectInput/DirectDraw initialisation evidence integ8 named, under a bounded effort (no more
   than a third of the lane).
4. Run test_gate, verify.py, symbols.py check, funcmap --check, status.py and readme.py.

No commits. Report: build/proof1/REPORT.md with closed before→after, STRICT before→after and remaining blockers
ranked.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
