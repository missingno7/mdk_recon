# Research: shared inline math helpers that block several lanes

Several lanes are stopped by the same kind of residue: a recurring x87 sequence that looks like an inlined
helper or macro shared across TUs.
- Camera cross-product helper: render03 (`render_d3d_test` and 4 functions, 1,916 B RELOC_NORMALIZED),
  core20 `airstrike_anim` and camera (research/stackslots/REPORT.md "airstrike").
- Plane-distance helper "identified in four TUs": render07 `BSP_PlaceObjects` is DIFF, holding 4,412 B
  RELOC_NORMALIZED and 2,012 B.
- core07 xform3d: three point-transform functions share an x87 sequence present in all three oracle builds.
- Possibly core21 `muse5_plane` (scheduling) and render09 `draw_tri` (register selection).

Read those lanes' `candidates/<lane>/REPORT.md` sections and `docs/codegen_rules.md` (WCC386 11.0: `__inline`
keeps an out-of-line copy AND expands; macros expand).

Your directories: `research/helpers/` and scratch `build/helpers/` (short paths). Read-only elsewhere; do not
edit candidates/ or src/. No commits.

1. Census. Find every occurrence of these sequences in MDKD3D (and MDK95/MDK3DFX for corroboration): the
   instruction-shape signature, the operand roles, and the functions containing them. Check whether an
   out-of-line copy exists, which would indicate `__inline` rather than a macro.
2. Evidence for the original form. PS1 MAIN.SYM (research/ps1: are these real functions or inline there? names,
   signatures, source files, e.g. VECTOR/matrix helpers in the C++ port), Mac PowerPC names
   (research/mac/functions.csv), and the 1996 unoptimized demo (research/demo; is it a call there?).
3. Reconstruct each helper's natural C form (macro vs `__inline` function, argument order, temporaries,
   float/double types) with controlled synthetic TUs under the base profile. Then apply it in copies of the
   blocked lane TUs and measure with `tools/try.py` (lane fixtures/placements as documented in their reports).
   Use the allocator tracer (research/stackslots) for home and scheduling residue.
4. Deliver `research/helpers/REPORT.md`:
   - each helper's proposed source, the shared header it belongs in, and its evidence;
   - per affected function: before and after verdicts;
   - patches for the lane copies in `research/helpers/patches/`;
   - negative results.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
