# Infra round 6 + evidence: close the interpreter (tcmd_alien 00440BC8, 103,868 B)

State: src/main/tr_alcmd.c is canonical (integ5, build/integ5/REPORT.md). The interpreter is byte-equal modulo
relocation fields in the control with two empty comparisons. Without them the canonical function is 8 bytes short.
Two open items:

**A. Debug contributors (tool rule, you may edit tools/ and their tests).** Under profile base-d2 (D23) the
object has DWARF/debug segments whose fixups reference the local data contributions. Nine unmapped DWARF
references currently block all three local data contribution proofs. Debug segments are not in the linked image
(WLINK without debug options discards them). Design and implement a rule:
- debug-class segments (identify them by OMF class/segment names, not by heuristics on content) are excluded as
  placement witnesses and as contributors;
- their fixups neither prove nor veto image data placement;
- nothing else relaxes.

Add a failing control (a debug segment fixup can't make a wrong placement pass) and the positive case. Run
test_gate and verify.py (must stay at 824 STRICT). Report suggested decision text.

**B. Evidence for the two comparisons (case 56 operand < 0 at 004422d1; case 186 ival at 00443263).** The
oracle evaluates comparisons whose flags are immediately overwritten, i.e. dead tests. Find independent
evidence that the original source had such statements:
- the 1996 demo (research/demo; the same handler unoptimised?);
- PS1 (research/ps1, line-number spans);
- Mac (research/mac; does PPC keep any trace);
- macro evidence (an assert-style macro compiled empty in release, e.g. other dead tests elsewhere in the game
  binary with the same shape — search all PC code for compare-then-overwritten-flags patterns).

What C construct reproduces exactly those bytes under base-d2: `if (x < 0) ;`, an expression statement, or an
empty macro? Integrity rule: if the evidence doesn't establish it, say so; never suggest steering.

Your files: tools/ (proof code and tests only, no change to the inventory, boundaries or results classes),
`build/infra6/`, `research/deadtests/`. No commits. No publication; dry runs are fine. Report in
`build/infra6/REPORT.md`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
