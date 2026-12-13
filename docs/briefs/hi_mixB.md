# Reasoning lane `mixB`: leftovers of small TUs (astra high)

Read `docs/quickstart_draft.md`. AGENTS.md rules apply. Lane dirs: `candidates/mixB/<tu>/`, `build/mixB/`
(`$env:MDK_SCRATCH='build/mixB'`, short path).
Several small TUs, about 17,039 unmatched bytes in all. Order: largest remaining first, but skip a TU after about 25 builds
without a gain.

| TU | Range | Accepted fns | Remaining B | Canonical source |
|---|---|---|---:|---|
| wininput | 0046e4b0-0046ec65 | 1/7 | 1941 | src/share/wininput.c |
| winsound | 0046ec70-0046f433 | 6/23 | 1803 | src/share/winsound.c |
| window | 0046fc10-004701cb | 5/9 | 1140 | src/share/window.c |
| winkeys | 0046e310-0046e4a4 | 1/2 | 300 | src/share/winkeys.c |
| timer | 0043a120-0043a7d5 | 2/10 | 1701 | src/main/timer.c |
| processor | 0042db70-0042de59 | 0/2 | 745 | src/main/processor.c |
| winvideo | 0046f460-0046fc0f | 6/10 | 1248 | src/main/winvideo.c |
| ddraw | 00473d10-0047448c | 2/7 | 1900 | src/main/ddraw.c |
| gfxtback | 00475868-00475fc1 | 2/4 | 1781 | src/d3d/gfxtback.c |
| texture | 00474494-00475858 | 31/32 | 1284 | src/d3d/texture.c |
| palette | 004701d0-00470b37 | 9/15 | 1440 | src/d3d/palette.c |
| gfx_fade | 00416f80-0041744c | 5/8 | 572 | src/main/gfx_fade.c |
| picture_frame | 0042d9c0-0042db64 | 1/2 | 284 | src/main/picture_frame.c |
| gfx_rect | 0041f4a0-0041f62d | 2/4 | 269 | src/main/gfx_rect.c |
| gfx_span | 00416d00-00416f77 | 0/1 | 631 | src/main/gfx_span.c |

Per TU:
- `python tools/capsule.py <tu> --out candidates/mixB/<tu>/capsule.md`.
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

Keep outputs terse. Checkpoint candidates/mixB/REPORT.md and results.csv (column tu) after each TU, with a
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
