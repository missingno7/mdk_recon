# First whole PE section: .idata (research plus tool proposal, high; image milestone 3)

research/image1/REPORT.md milestone 3: target .idata as the first fully proven PE section. Trace library
selection and first use of imports, including the three DirectX names. Freeze an independently justified DLL
and symbol order. Relink at the oracle RVA under verified section placement, and compare 3,103 directory bytes
and 481 fill bytes without adjustment. Validate all 109 thunks and IAT targets, a further 654 AUTO bytes.

Ownership:
- write: build/idata1/, research/idata1/ (REPORT.md, evidence), and new tools/idata.py with
  tools/test_idata.py;
- read everything else.

A proof integrator is editing recovery.json, config/symbols.json and the certificate tools, so don't edit those.
No commits.

**Tasks:**
1. Establish import order and DLL order from evidence independent of the oracle's own .idata layout:
   - import libraries in the Watcom 11.0 and DirectX SDK installs (C:\tools, read-only);
   - first-use order in our rebuilt objects;
   - WLINK's documented import ordering rules.
   Show that the order is derived, not copied.
2. Build tools/idata.py, which:
   - links the import section with WLINK 11.0 from our objects plus the pinned import libraries, or generates
     it by the proven rule;
   - compares every .idata byte (directory, ILT, IAT, hint/name, DLL names, fill) and the 109 thunks in AUTO
     against the primary;
   - reports mismatches.
   Tests: a positive control, plus negative controls (reordered import, wrong hint, missing fill).
3. If everything matches, write a decision proposal, build/idata1/D34.md: SECTION_STRICT as a proof level for a
   whole PE section, its rules, and how it's counted separately. Don't publish.

Final answer: `STATUS:` plus ≤10 lines: .idata bytes equal / total, thunks equal / 109, and whether the order
derivation is independent.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
