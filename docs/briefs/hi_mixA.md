# Reasoning lane `mixA`: leftovers of small TUs (astra high)

Read `docs/quickstart_draft.md`. AGENTS.md rules apply. Lane dirs: `candidates/mixA/<tu>/`, `build/mixA/`
(`$env:MDK_SCRATCH='build/mixA'`, short path).
Several small TUs, about 24,933 unmatched bytes in all. Order: largest remaining first, but skip a TU after about 25 builds
without a gain.

| TU | Range | Accepted fns | Remaining B | Canonical source |
|---|---|---|---:|---|
| optperf | 0042a8e0-0042b4cb | 1/8 | 3011 | src/main/optperf.c |
| optjoy | 00428130-00428ce3 | 4/9 | 2627 | src/main/optjoy.c |
| optload | 00428cf0-00429729 | 2/5 | 2489 | src/main/optload.c |
| optmouse | 00429d40-0042a8d5 | 5/9 | 2413 | src/main/optmouse.c |
| hud | 00420830-0042112f | 2/7 | 2136 | src/main/hud.c |
| options | 00426050-00427a56 | 17/18 | 2116 | src/main/options.c |
| optd3d | 00475fe8-00476fe8 | 6/9 | 1964 | src/d3d/optd3d.c |
| optkey | 00427a60-0042812e | 2/4 | 1686 | src/main/optkey.c |
| main | 00401cb8-00402b3b | 6/9 | 2496 | src/main/main.c |
| gf_text | 00415620-004160b7 | 6/15 | 1975 | src/main/gf_text.c |
| readcfg | 0042e610-0042eba4 | 2/3 | 824 | src/main/readcfg.c |
| opthelp | 00425e70-00426045 | 3/4 | 229 | src/main/opthelp.c |
| demo | 0040a460-0040a784 | 4/5 | 436 | src/main/demo.c |
| input | 00421130-00421343 | 0/3 | 531 | (no canonical file yet: start from candidates/*/input.c) |

Per TU:
- `python tools/capsule.py <tu> --out candidates/mixA/<tu>/capsule.md`.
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

Keep outputs terse. Checkpoint candidates/mixA/REPORT.md and results.csv (column tu) after each TU, with a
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
