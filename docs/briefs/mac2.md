# Mac PPC code as expression evidence, systematically (matching lane, medium; D33)

Round 2's choice files found 2 STRICT, and **both came from the Mac PPC bodies** (research/choice2/REPORT.md):
- STREAMER_Update_: the Mac divides in double precision, so the source has a double literal;
- SAVE_RecordGame_: the Mac compares state==3, with the call in both arms.

The demo and PS1 lines didn't produce wins there. The Mac 1.0.1 code is the same source under a non-Watcom
compiler (research/mac: pc_names.csv has 804 pairs, 643 high; tracebacks, parameter lists and types). It keeps
literal types, double vs float arithmetic, redundant tests, evaluation order and call arguments, which Watcom's
optimiser hides or reorders.

Ownership:
- write: candidates/mac2/ and build/mac2/ (cleaned with `tools/permute.py --clean`);
- canonical files are read-only; no commits.

Targets: every unmatched game function with a high or medium Mac pair (research/evidence1/matrix.csv), smallest
current distance first, all sizes. Skip what choice2 already solved.

**For each target:**
1. Disassemble the paired PPC body (capstone PPC, big-endian; research/mac tools show the PEF layout). Never
   execute Mac code. Run Python with `-I` on extracted Mac data.
2. Write a short **fact list**:
   - precision of each arithmetic operation (fadd vs fadds, frsp rounding points);
   - integer and float literal types;
   - every comparison and branch, including redundant or dead ones;
   - call order and arguments;
   - stores that the retail build may have merged or removed;
   - loop structure.
3. Compare the facts against the canonical C. Every disagreement is an alternative in a scoped choice sidecar.
   Enumerate with permuter v3 in the full TU, peers protected. At most 2 rounds, about 12 minutes per target.

Watch `__LINE__`: preserve line counts in TUs with asserts. Platform-only Mac code (Toolbox calls, FSSpec) is
not evidence for the PC source.

Final answer: `STATUS:` plus ≤12 lines: targets processed, improved, exact, which fact class won (precision,
redundant test, literal, order...), `YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
