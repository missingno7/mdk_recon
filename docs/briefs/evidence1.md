# Evidence-coverage matrix for every unmatched function (research lane, medium; D33)

Direction (docs/decisions.md D33): use fact-dense sources first; reasoning-only matching last. Build the matrix
that decides the order.

Ownership:
- write: research/evidence1/ (REPORT.md, matrix.csv, plan.csv);
- read everything.

No canonical edits, no commits. A demo lane (research/demo2) and an object-certificate publish are running; use
demo2's outputs if they exist when you finish, otherwise research/demo.

**Rows:** every eligible game and asm function without an accepted STRICT claim (recovery.json; config/functions.json
eligible), plus pending-binding STRICT functions, as a separate section.

**Columns, one per source, each with a strength grade and pointer.** Use only what each source actually supports:
- **Mac PPC:** traceback name, encoded parameter list, types, and the PPC body as expression and dead-code
  evidence (research/mac: pc_names.csv, tracebacks.csv, types.csv, compare.csv).
- **PS1 MAIN.SYM:** function name, line-number table (statement count and line spans), locals and register or
  stack storage, types and struct layouts, source file and TU order (research/ps1: functions.json, lines.json,
  types.json, units.json, sourcefiles.json; research/crosswalk).
- **Demo:** unoptimised counterpart (research/demo or demo2 correspondence).
- **External RE ports** (refs/external mdk-godot, mdk-sdl, mdk-recomp): reimplemented function or address match.
- **Strings, asserts and embedded paths;** callers and callees already STRICT; shared globals proven.
- **Residue class** (research/permtool3/rows.csv, research/blockers1/blockers.csv) and current distance.

**Outputs:**
1. matrix.csv.
2. plan.csv: ranked work order, by evidence score times bytes, with low distance as a tiebreak. For each of the
   top 40, name the concrete evidence to apply first, e.g. "PS1 lines show 3 statements + local `tmp` in
   register; Mac PPC computes x before y; demo shows a for loop".
3. REPORT.md:
   - which sources are underused;
   - how many functions have 3+ sources;
   - which evidence was never applied to source, e.g. PS1 local variable names and storage, line counts, Mac
     parameter types.
   - recommend 2-3 lane designs: an "apply PS1 locals and types" pass, a "Mac rename and signature" pass, and
     demo-guided choice files.

Final answer: `STATUS:` plus ≤12 lines including counts by number of sources and the top 10 of plan.csv.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
