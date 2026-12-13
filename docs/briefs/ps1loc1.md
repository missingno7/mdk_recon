# Apply PS1 MAIN.SYM locals, storage, types and line tables to the top evidence targets (matching lane, medium; D33)

Order of work comes from research/evidence1/plan.csv; take the top rows that are unmatched. Evidence is in
research/ps1 (functions.json, lines.json, types.json, types_render.h, units.json) and research/crosswalk; the
report section is research/evidence1/REPORT.md "PS1 locals and types". Original names are now in canonical source
(commit ba9a069).

**Second check: the demo.** research/demo2 has 260 demo↔retail pairs and the demo profile (Watcom 10.6
`-bt=dos -mf -s -5r -d2 -of -fpi87`, on the C:\tools watcom-10.6 install). For any target with a demo pair,
compile your candidate with the demo profile too, and compare against the demo body (research/demo2 scripts show
how). A structural edit that improves retail and the demo together is preferred, and one that worsens the demo
needs a written reason.

Ownership:
- write: candidates/ps1loc1/ and build/ps1loc1/ (short paths, cleaned at the end);
- canonical files are read-only; no commits.

**For each target**, in plan order (draw_damp, DAMP_ControlSnowBoard, tmove_damp, traversal_action,
traversal_load, STREAM_init, draw_tri, calc_camera, draw_arena, DAMP_HandleSliding, then further rows):
1. Apply what the PS1 symbols state:
   - local names and count;
   - block scopes, where the PS1 block records show them;
   - register vs stack storage, as a hint about lifetime;
   - aggregate types and field order;
   - signedness;
   - statement count and line spans (lines.json), as a check on missing or extra statements.
   Keep the source natural. PS1 storage hints are from a different compiler: use them for structure, not as
   orders.
2. Compile in the full canonical TU with its retail profile. Protect peers. Then run the permuter v3
   enumeration (tools/permute.py, docs/permuter_draft.md) on the PS1-shaped candidate with a short budget,
   10 minutes per target.
3. Record the score before → after for retail (and the demo where paired), and keep exact matches with their
   replay receipts.

Budget: about 20 minutes per target, and stop a target early if PS1 data adds nothing new.

Final answer: `STATUS:` plus ≤12 lines: per target retail before→after (and demo), `YIELD: <functions>, <bytes>`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
