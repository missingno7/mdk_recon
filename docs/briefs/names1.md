# Symbol pass: adopt original Mac and PS1 names (designated integrator, canonical write access; D33, Q10)

Evidence:
- research/mac: pc_names.csv lists 804 PC entries mapped to Mac 1.0.1 traceback names (643 high, 149 medium,
  12 low); conflicts.csv; types.csv; parameter lists.
- research/crosswalk names.csv / globals.csv: PS1 MAIN.SYM proposals, 124 high names and 35 high globals.
- research/evidence1/REPORT.md, "Mac names and signatures": current C shares 99 of 121 names, and 22 need an
  audit.
- docs/questions.md Q10: src/include/mac_names.h aliases 49 Mac spellings to PC labels. Retire it.
- D6: name classes (`original` needs crosswalk evidence; `label` is ours). The symbols.py tools (amend, check).

Accepted: 1,062 STRICT, 12 OBJECT_STRICT, 1 SEGMENT_STRICT. A demo research lane runs read-only.

**Tasks:**
1. **Adopt names.**
   - High-confidence names, where Mac and PS1 agree or one is high with a unique structural pairing: adopt them
     as `original` with evidence pointers, through symbols.py amend (never by hand).
   - Medium names: adopt only with a second independent witness. Otherwise record them as `original-candidate`.
   - Conflicts with labels on matched functions: rename to the original name, and keep the old label in aliases
     or previous.
2. **Source renames:**
   - rename functions and globals in src/ (definitions, prototypes in src/include, call sites);
   - keep the Watcom register-calling external spelling rules (`name_`, `_name`);
   - retire mac_names.h;
   - apply Mac parameter names and types to prototypes where they're byte-neutral.
   Bytes must not change.
3. **Replay:** every accepted function, the object certificates and CONST2 must still pass. Watch for
   line-number-dependent constants: `__LINE__` in asserts changes bytes when lines are added or removed. Keep line
   counts per file unchanged, or prove neutrality by replay.
4. Run test_gate, verify.py, symbols.py check, funcmap --check, status.py and readme.py.

No commits. Report: build/names1/REPORT.md with counts: names adopted by class, renames, conflicts resolved, and
names withheld with the reason.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
