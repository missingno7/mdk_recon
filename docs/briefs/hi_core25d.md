# Reasoning lane `core25d`: leftovers of `tr_alien` (astra high)

Read `docs/quickstart_draft.md`. AGENTS.md rules apply. Lane dirs: `candidates/core25d/`, `build/core25d/`
(`$env:MDK_SCRATCH='build/core25d'`, short path).
Start: `python tools/capsule.py tr_alien --out candidates/core25d/capsule.md`, then read it by section.

**Assignment:** TU `tr_alien` 0043a7e0-0044021d, 49 functions, 23101 B. 36 functions
(11517 B) are accepted STRICT. Copy canonical `src/main/tr_alien.c` to your lane and extend; never lose an accepted
function (check after every build). Earlier attempts: candidates/core25c/REPORT.md and results.csv (residue
table only). Free permuter hints, if any: build/perm/q*_<va>/best0.diff.

**Method, per unmatched function, smallest first:**
- SHAPE (size differs): rebuild the control flow block by block from the capsule disassembly; the size difference
  tells you which statements are missing or extra. Then fix the expression forms and the types.
- SAME-SIZE: reason about the cause: declaration order and types, temporaries, operand order, `0` vs `0.0`,
  int/float conversions, struct-copy vs field, a shared inline helper (research/helpers). Use the allocator
  tracer (research/stackslots/trace.py, predict.py) for stack-slot residue.
- Budget about 15 builds per function, then move on and record the best state and the first mismatch.
- Since D27, a change to the TU's CONST/_DATA contribution is fine if it re-proves; don't revert improvements for
  that reason alone.
- Proof blockers: one line each (VA, field, reason).

Keep outputs terse. Checkpoint REPORT.md and results.csv every ~5 functions.
End: the whole-TU dry run (`promote.py --imply --placements`) and
`YIELD: <dry-run STRICT functions>/<total> functions, <bytes>/<total> bytes`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
