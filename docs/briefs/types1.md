# Struct and type audit against PS1 and Mac type evidence (evidence lane, medium; D33)

Wrong field types or order cause the "insert/delete" residue that search can't fix. Evidence:
- research/ps1 types.json and types_render.h: PS1 MAIN.SYM struct, union, enum and typedef layouts with
  offsets;
- research/mac types.csv: 41 named Mac types, plus encoded parameter lists;
- research/crosswalk structs.json and field_sites.csv;
- research/datalayout.
Our types live in src/include/*.h.

Ownership:
- write: research/types1/ (REPORT.md, diffs.csv) and candidates/types1/ (header candidates); scratch
  build/types1/ (cleaned);
- canonical files are read-only, no commits.

**Tasks:**
1. For every struct used by an unmatched or pending function, compare our definition with PS1 and Mac. Check
   field order, sizes, signedness (char vs unsigned char, short vs int), float vs int, array sizes, padding and
   pack(1), and nested structs. Allow for platform differences (pointer size, MIPS alignment, endianness) and
   explain each one. diffs.csv: struct, field, ours, PS1, Mac, PC field-site evidence (actual offsets and access
   widths used by the oracle, e.g. movsx vs movzx, word vs dword), verdict.
2. Prioritise differences that the PC oracle's access widths confirm. For each confirmed fix, compile every TU
   that includes the header. No accepted function may break. Report which unmatched functions improve or
   become exact.
3. Keep header diffs and receipts for exact matches.

Final: `STATUS:` plus ≤10 lines: confirmed type differences, functions improved or exact,
`YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
