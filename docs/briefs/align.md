# Research: WCC386 11.0 selective label alignment (interpreter blocker)

The 104 KB interpreter tcmd_alien (candidates/vm02, build 99) is structurally complete: 3303/3467 placed blocks.
It is blocked by alignment: the compiler sometimes pads a label (one byte 90, `mov eax,eax`, `lea eax,[eax]`) and
our build doesn't, or the reverse.
- First structural mismatch: a missing NOP at +0xfc23 (VA 004507eb, case 74), after which everything shifts by
  -1; then the table fill at +0x12d11, shift -4.
- Earlier, an addition of cases 213 and 214 flipped padding in case 49.

Read `candidates/vm02/REPORT.md` (especially the alignment sections and the compiler notes near "WCCD386.DLL
... RVA 764d1"), `candidates/vm02/alignment.py`, `predict.py`, `tiny.py`, `recycle.py` and their outputs. The
previous lane traced the decision with GDB on the compiler:
- at -5r a label gets alignment 4 only when a flag is -1, else 1;
- the pad is (-PC & mask);
- it suspects the flag comes from recycled compiler memory, i.e. state left over from earlier code in the same
  compilation.

Your directories: `research/align/`, scratch `build/align/` (short paths). Read-only elsewhere; do not edit the
vm02 lane. Only the pinned compiler; never modify C:\tools. Running the compiler under a debugger for analysis
is fine. No commits; no background processes left running.

**Goal:** a predictive, source-level rule for when a label gets the alignment flag, good enough to make the
case 74 pad appear in a natural way (statement or declaration form, construct kind, ordering of earlier code,
a function or TU-level property).
- Use one-axis probes: tiny TUs that flip the decision, then the real TU.
- If the flag really depends on uninitialised or recycled compiler memory, find out what determines its
  contents: earlier functions in the TU, the earlier statement count, declaration order, compile environment,
  or input file size and path length. Then find out whether that is reproducible and controllable by legitimate
  source structure, e.g. function order or what precedes it in the TU.
- The DOS/NT environment matters too: run the same TU under the same command twice, at different paths and
  with different environment sizes.

**Budget:** about 80 compiles in the real TU plus probes. Stop early with a clear negative result if the
decision proves to depend on uncontrollable state. In that case quantify how often and where it occurs.

**Output:** `research/align/REPORT.md` with the rule (or negative result), the probes, and a concrete source
change for case 74 and the table fill if one exists, validated on build 99 with blockdiff and peers unchanged. First line `STATUS:`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
