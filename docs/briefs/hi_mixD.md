# Reasoning lane `mixD`: leftovers of small TUs (astra high)

Read `docs/quickstart_draft.md`. AGENTS.md rules apply. Lane dirs: `candidates/mixD/<tu>/`, `build/mixD/`
(`$env:MDK_SCRATCH='build/mixD'`, short path).
Several small TUs, about 14,869 unmatched bytes in all. Order: largest remaining first, but skip a TU after about 25 builds
without a gain.

| TU | Range | Accepted fns | Remaining B | Canonical source |
|---|---|---|---:|---|
| cyl_coll | 004093e0-0040a2d0 | 2/7 | 3580 | src/share/cyl_coll.c |
| strikean | 004398f0-0043a036 | 0/2 | 1862 | src/main/strikean.c |
| savegame | 0042ebb0-00430cd8 | 30/32 | 1896 | src/main/savegame.c |
| muse5 | 004779b0-0047915c | 11/13 | 1624 | src/main/muse5.c |
| endlev | 0040a9e0-0040b7e9 | 11/14 | 1528 | src/main/endlev.c |
| 3d_sound | 00402b40-00403c68 | 30/31 | 812 | src/main/3d_sound.c |
| stats | 00431b00-0043393d | 15/16 | 720 | src/main/stats.c |
| finish | 00476ff0-004779a7 | 12/14 | 679 | src/main/finish.c |
| tr_pick | 0046c440-0046da06 | 14/15 | 608 | src/main/tr_pick.c |
| gifwrite | 00420040-00420827 | 10/12 | 572 | src/share/gifwrite.c |
| xform3d | 0046da10-0046e30c | 12/17 | 556 | src/share/xform3d.c |
| streamer | 00439000-004398ef | 8/9 | 432 | src/main/streamer.c |

Per TU:
- `python tools/capsule.py <tu> --out candidates/mixD/<tu>/capsule.md`.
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

Keep outputs terse. Checkpoint candidates/mixD/REPORT.md and results.csv (column tu) after each TU, with a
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
