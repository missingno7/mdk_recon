# Proof closure 2: bindings that unlock object certificates (designated integrator, canonical write access)

Accepted: 1,062 STRICT, 12 OBJECT_STRICT, 1 SEGMENT_STRICT (D32). Inputs:
- research/objcert1/pending.csv and build/objcert1/pending.json: 20 objects blocked by pending bindings, ranked.
  fade (menu_palette), findhit and mdkfopen (_IsTable) need 1 binding each; pixel_remap, raster_float,
  raster_line and readbin need 2; d3d_overlay, draw_scan, message, pause and perfchec need 3.
- build/proof1/REPORT.md: `damp_loc` alone would close 10 functions.
- Rules: D15-D20, D24, D27/D27a, D29, D32. Original names are now adopted (commit ba9a069).

A matching lane writes only candidates/ps1loc1. Don't touch it.

**Tasks:**
1. Prove the bindings in pending.csv order, then damp_loc, with independent evidence:
   - unique data contributions;
   - references from closed functions;
   - Mac/PS1 global names where D6 evidence holds.
   Publish through the tools, in batches, with full replay. Note the layout blockers (†) and resolve them only
   under existing rules.
2. After each batch, rerun the D32 certificate stage, and certify every object that becomes eligible.
3. Run test_gate, verify.py, symbols.py check, funcmap --check, status.py and readme.py.

No commits. Report: build/proof2/REPORT.md with closed before→after and OBJECT_STRICT before→after.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
