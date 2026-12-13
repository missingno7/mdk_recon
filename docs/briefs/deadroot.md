# Root cause of the two dead compares in tcmd_alien (research lane, high; replaces the D25 guess if found)

The user wants the real original construct, not a placeholder. D25 reconstructs two unconsumed compares as
`if (operand < 0) {}` (case 56, 004422d1) and `if (ival) {}` (case 186, 00443263). Read research/deadtests/REPORT.md
first: it was inconclusive, but it did not use the angles below. tr_alcmd.c builds with base-d2, i.e. unoptimised
(D23).

Ownership:
- write: research/deadroot/ and build/deadroot/ (scratch);
- read-only elsewhere.

No canonical edits, no commits. Never run demo, PS1 or Mac code; run Python with `-I` on extracted data.

**New angles:**
1. **PS1 line gaps.** MAIN.SYM line events: case 56 has 1268-1271, then 1275 and the next handler at 1281; case
   186 has 1521, 1522, 1527, 1530 and 1531. Lines 1272-1274 and 1523-1526 emit no code on PS1 (optimising GCC). A
   body compiled out on PS1 but leaving a compare on unoptimised PC fits `if (cond) { MACRO(...); }`, where MACRO
   expands to nothing in release. Quantify the gaps. Check whether other line gaps in TR_ALCMD.CPP and nearby
   units line up with PC compares that have no consumer, or with debug strings.
2. **Demo bodies.** The Aug-1996 demo is unoptimised and debug-style; its compiler profile is known
   (research/demo2: Watcom 10.6 `-bt=dos -mf -s -5r -d2 -of -fpi87`). Decode the demo's case 56 and case 186
   handlers fully (research/demo, demo2 correspondence and dispatch). Do they contain a live branch, a call, a
   debug print, a string reference? Any debug output routine in the demo (strings with %d, "alien", "cmd",
   "op"), and its callers in the interpreter?
3. **Mac case 186** at +1bfbc: what follows the unconsumed compare? Look for a call removed by the Mac compiler,
   a branch to the next statement, or a traceback-named debug function anywhere in the Mac binary.
4. **Compiler controls under base-d2.** Enumerate every natural construct that leaves exactly that compare with
   unused flags in Watcom 11.0 `-d2`:
   - `if (c) {}` and `if (c);`;
   - `if (c) MACRO();` with an empty macro;
   - `if (c) { (void)0; }`;
   - an empty-expanding `assert` or `DPRINTF` under NDEBUG, and do-while(0) macros;
   - `c ? (void)0 : (void)0`;
   - an empty `while`/`break`.
   Record byte identity for each. Find the constructs that also reproduce the PS1 line spans: the PS1 lines come
   from the same source file, so the line count between statements constrains the macro call's shape.
5. **Search our own headers and the external RE ports** (refs/external) for debug macros (DPRINTF, DEBUG,
   TRACE, ASSERT, dbg) and for names in Mac or PS1 symbols that look like debug routines (e.g. debug_printf,
   dprintf, ShowMessage) with no PC body.

**Output:** research/deadroot/REPORT.md.
- If a construct is supported by at least two independent sources, give it, plus a byte-identity proof under
  base-d2 in the full TU (build/ only, peers checked).
- Otherwise rank the hypotheses, with evidence for and against each.

Final answer: `STATUS:` plus ≤10 lines: the root cause found or not, the construct, the evidence sources.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
