# Interpreter stage 2: tcmd_alien skeleton (lean lane)

Read only `docs/quickstart_draft.md` and `research/vm/REPORT.md` (the plan: sections "Verified retail structure",
"Frame evidence", "Q9 one-axis tests", "Proposed work" stage 2). AGENTS.md rules apply.
Lane dirs: `candidates/vm02/`, `build/vm02/` (`$env:MDK_SCRATCH='build/vm02'`).

**Facts already settled:**
- Profile: D23 maps src/main/tr_alcmd.c to `base-d2`. It is picked automatically for `--tu
  src/main/tr_alcmd.c`; never pass --profile.
- Start from `candidates/vm01a/tr_alcmd.c` (all 26 peers compile; 11 STRICT, 15 RELOC_NORMALIZED) and its
  placements. Copy them into your lane. Never lose a peer's verdict; check that after every build.
- Pilot material is in research/vm/ (pilot.c, cases.csv, frame maps, profile_probe.py).
- `tools/blockdiff.py` is the progress meter (diagnostic only).

**Goal:** replace the extern `tcmd_alien` with a real C function, as the plan's stage 2 describes:
- the entry (112-instruction shape), the common locals and frame, cursor/op/index handling, fetch, guard, pause
  and the default/error paths;
- all 253 case labels in one switch, in physical order, with the three default holes;
- the shared exits.

Case bodies can be minimal placeholders at first (`break;` or the pilot's handlers), but the frame homes,
dispatch placement and reload pattern must match. Then add the pilot's handlers back, plus a few easy ones, as
stability controls.

**Measure each build** with blockdiff, and record the first mismatch offset and the frame distances
(spill/cursor/index vs retail -a8/-b0/-74/-f0) in `candidates/vm02/progress.csv`.

**Stop rules:**
- Stop after 25 builds if the entry sentinel, dispatch placement or reload pattern still fails; report the
  smallest counterexample.
- Otherwise continue until the skeleton plus 10-15 handlers are stable over two additions.
- Keep outputs terse. Checkpoint REPORT.md every ~5 builds.

**End:** REPORT.md with the frame and dispatch findings, blockdiff numbers, the peers' verdicts unchanged or
better, and a recommendation for stage 3 (common macros). The whole-TU dry run counts only if it improves the
peers. First line `STATUS:`, then `YIELD: <blocks matched>/<3467 reachable blocks>, peers <STRICT>/26`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
