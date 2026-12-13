# Proof closure 3: remaining bindings, data placements, more certificates (designated integrator)

State: 1,064 STRICT; game closed 542; OBJECT_STRICT 20; SEGMENT_STRICT 1 (CONST2). Prior reports:
build/proof2/REPORT.md (3 named bindings, 5 BSS placements, layout blockers; next: the opthelp and optload CONST
placements), research/objcert1/pending.csv, research/image1/tus.csv (41 near-complete objects).
Rules: D15-D20, D24, D27/D27a, D29, D32.

An import-table research lane runs in parallel. It writes only build/idata1/, research/idata1/ and a new
tools/idata.py. Don't touch those.

**Tasks:**
1. The opthelp and optload CONST placements, then the remaining BSS placements and the 3 named bindings, with
   independent evidence only.
2. All remaining pending-binding STRICT functions: rank the bindings by functions unlocked
   (build/proof1/bindings.csv approach), and prove them in batches with full replay.
3. After each batch, run the D32 certificates. Then, for near-complete objects, list exactly which contribution
   blocks each one (missing data record, alignment fill, an unmatched function), so I can route matching to
   functions that complete an object.
4. **SEGMENT_STRICT candidates:** check whether any other logical segment can become complete, e.g. small
   CONST/_DATA slices, XI/YI, DATA32. Certify what holds under D32.
5. Run test_gate, verify.py, symbols.py check, funcmap --check, status.py and readme.py.

No commits. Report: build/proof3/REPORT.md with closed, OBJECT_STRICT and SEGMENT_STRICT before→after, and
"objects blocked by exactly one unmatched function" (that list routes matching).

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
