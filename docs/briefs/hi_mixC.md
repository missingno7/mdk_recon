# Reasoning lane `mixC`: leftovers of small TUs (astra high)

Read `docs/quickstart_draft.md`. AGENTS.md rules apply. Lane dirs: `candidates/mixC/<tu>/`, `build/mixC/`
(`$env:MDK_SCRATCH='build/mixC'`, short path).
Several small TUs, about 14,315 unmatched bytes in all. Order: largest remaining first, but skip a TU after about 25 builds
without a gain.

| TU | Range | Accepted fns | Remaining B | Canonical source |
|---|---|---|---:|---|
| draw_tri | 0040e770-0040f9bf | 1/2 | 3880 | src/main/draw_tri.c |
| drawbsp | 0040b7f0-0040d6b2 | 11/14 | 3280 | src/main/drawbsp.c |
| d3d_execute | 00470dc0-0047260c | 9/11 | 2436 | src/d3d/d3d_execute.c |
| drawobj | 0040daf0-0040e71f | 10/13 | 1652 | src/share/drawobj.c |
| draw_effect | 0040d6c0-0040dae4 | 0/1 | 1060 | src/main/draw_effect.c |
| blit_scale | 00404690-00404aff | 1/2 | 616 | src/share/blit_scale.c |
| float_raster_wrap | 00415540-00415614 | 0/1 | 212 | src/share/float_raster_wrap.c |
| setupob | 00430cf0-00431088 | 0/2 | 920 | src/share/setupob.c |
| loadbsp | 00422900-00422a03 | 0/1 | 259 | src/share/loadbsp.c |

Per TU:
- `python tools/capsule.py <tu> --out candidates/mixC/<tu>/capsule.md`.
- Copy the canonical source into your lane and extend it; never lose an accepted function (check after every build).
- Earlier attempts: candidates/*/REPORT.md for that TU (residue tables only).

**Method, per unmatched function:**
- SHAPE (size differs): rebuild the control flow block by block from the capsule disassembly.
- SAME-SIZE: reason about the cause: declaration order and types, temporaries, operand order, `0` vs `0.0`,
  conversions, a shared inline helper (research/helpers). Use the allocator tracer (research/stackslots) for
  stack slots.
- Budget about 15 builds per function.
- D27/D27a: changes to CONST/_DATA/_BSS contributions are fine if they re-prove; don't revert for that alone.
- Proof blockers: one line each.

Keep outputs terse. Checkpoint candidates/mixC/REPORT.md and results.csv (column tu) after each TU, with a
whole-TU dry run (`promote.py --imply --placements`) for each TU you changed.
End: `YIELD: <new dry-run STRICT functions> new functions, <new bytes> new bytes` over all TUs.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
