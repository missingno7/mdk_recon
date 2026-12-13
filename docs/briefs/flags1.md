# Per-TU compiler flag probes (mechanical CPU job)

Some residue may come from per-module compiler flags: tr_alcmd.c turned out to be unoptimised (D23), and
research/blockers1 lists a "compiler flags or profile" family of about 9.7 KB.

Ownership:
- write: build/flags1/ (short paths, cleaned except the results) and research/flags1/ (REPORT.md, results.csv);
- read everything.

No canonical edits, no commits.

**Steps:**
1. For every TU in recovery.json that has unclaimed eligible functions, compile the canonical source under a
   flag matrix with tools/cc.py (Watcom 11.0 wcc386; add 10.6 only for TUs where 11.0 is far off). The base profile is `-zq -bt=nt -mf -5r -s -oaxt -of+ -fpi`. Vary one axis at a time:
   - `-d2` / `-d1` (unoptimised, as for tr_alcmd);
   - `-ox` vs `-oaxt`, `-ol`/`-ol+`, `-oi`, `-or`, `-on`;
   - `-of` vs `-of+`;
   - `-3r`/`-4r`/`-5r`/`-5s`;
   - `-fp3`/`-fp5`, `-fpi87`;
   - `-zp1`/`-zp4`;
   - `-s` off;
   - `-ei`, `-zc`.
2. For every unclaimed function, record the best distance per variant against the base distance, and whether
   any already-STRICT function in the TU breaks. Flag any variant that improves all unclaimed functions of a TU
   while keeping its STRICT ones.
3. Keep the reasoning short; this is a scripted batch job, run in the foreground. No background processes left.

Final: `STATUS:` plus ≤8 lines: TUs probed, any variant that improves a TU as a whole, exact matches found.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
