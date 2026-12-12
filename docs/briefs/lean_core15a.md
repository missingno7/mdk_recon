# Matching lane `core15a` (lean pilot)

Read only `docs/quickstart_draft.md` (it replaces worker_brief.md and verification.md for matching; open a
verification.md section only when a proof question needs it). AGENTS.md rules apply.
Lane dirs: `candidates/core15a/`, `build/core15a/` (`$env:MDK_SCRATCH='build/core15a'`).

**Start:** `python tools/capsule.py 3d_sound --out candidates/core15a/capsule.md`, then read that capsule. It has
functions, names and signatures, annotated disassembly, data, callers and callees, types, notes and commands.
Do not grep the big CSVs or dump raw disassembly unless the capsule lacks something; if so, note the gap in your
report. Iterate with `python tools/loop.py` (terse); use try.py or promote.py only for receipts and the final dry run.

**Assignment:** TU `3d_sound` 00402b40-00403c68, 31 functions, 4392 bytes.
Completion: `src/main/3d_sound.c` is canonical with accepted functions. Copy it to your lane and extend; never lose an accepted function.

**Rules for cost:**
- Keep outputs short.
- Checkpoint REPORT.md and results.csv every ~5 functions.
- Per function: at most 8 unsupported variants, then move on. For register/stack/scheduling residue, record the
  function for the permuter (one line: VA, residue class) instead of searching by hand.
- Proof blockers go to the report as one line each (VA, field, reason). Do not work around them.

End: whole-TU dry run (`promote.py --imply --placements`) and
`YIELD: <dry-run STRICT functions>/<total> functions, <bytes>/<total> bytes`.

## General constraints
- Repository root: D:\Prog\mdk_recon. Read AGENTS.md rules (already loaded). `assets/` is read-only.
- Write only inside the directories assigned to you above. No git commits. No background processes left running.
- Work autonomously; never wait for input. Verify claims with commands; distinguish verified facts, supported
  hypotheses and speculation explicitly in your report. Record negative results too.
- Put bulky output in your assigned directory. Write a `REPORT.md` there (findings, evidence with commands,
  open questions, suggested next steps) plus machine-readable files (JSON/CSV) for anything tabular.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 15 lines: outcome,
  key evidence (command -> result), blockers, suggested next step.
