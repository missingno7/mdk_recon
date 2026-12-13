# Revert D25 (user decision): remove the two reconstructed dead tests from tr_alcmd.c (designated integrator)

The user decided (2026-12-13) to revert D25. In src/main/tr_alcmd.c, remove exactly these two source lines:
- line 701: `if (operand < 0) {} /* dead test kept by the unoptimised build (D25) */`
- line 829: `if (ival) {} /* dead test, also on Mac PPC (D25) */`

Keep line counts in mind: a `__LINE__` inside an assert can change bytes elsewhere (seen in optdispl.c). Replace
each line with nothing, i.e. delete the statement but keep an empty line or a plain comment such as
`/* D25 reverted: dead test removed */`, whichever preserves the other functions' bytes. Verify both ways and
choose the one that changes fewest accepted functions. The removal must be real: no other construct that
reproduces the dead compare.

Accepted state now: 1,064 STRICT. tr_alcmd.c has 27 accepted functions (120,055 B), including tcmd_alien_
(103,868 B), which depends on D25.

**Tasks:**
1. Make the edit and compile the TU (profile base-d2, D23). List which accepted functions in tr_alcmd.c (and any
   object or segment certificate) no longer replay STRICT.
2. Withdraw exactly those claims from recovery.json through a documented demotion path:
   - if tools/promote.py has none, add a minimal `--withdraw <tu> <names...>` mode that requires a decision id,
     removes only the named claims, and replays everything else with full verification;
   - add a test, including a negative control: withdrawing a claim that still replays STRICT without
     `--force-decision` is refused;
   - every other accepted claim must still replay.
3. Mark the withdrawn functions DIFF and record the residual bytes for each: expected 2 compare sites in
   tcmd_alien_.
4. Update docs: in build/revert25/D35.md, write the decision text for me (D35: D25 reverted by user decision;
   claims withdrawn; the D25 evidence stays on record in research/deadtests).
5. Run test_gate, verify.py (with certificates), symbols.py check, funcmap --check, status.py and readme.py.

You may edit src/main/tr_alcmd.c, recovery.json, config/symbols.json (statuses only), tools/promote.py,
tools/test_gate.py and README.md. No commits. Report: build/revert25/REPORT.md with STRICT before→after.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
