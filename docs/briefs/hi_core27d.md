# Matching lane `core27d` (lean, high effort, big-function residue)

Read only `docs/quickstart_draft.md` (it replaces worker_brief.md and verification.md for matching; open a
verification.md section only when a proof question needs it). AGENTS.md rules apply.
Lane dirs: `candidates/core27d/`, `build/core27d/` (`$env:MDK_SCRATCH='build/core27d'`).

**Start:** `python tools/capsule.py traverse --out candidates/core27d/capsule.md`, then read that capsule. It has
functions, names and signatures, annotated disassembly, data, callers and callees, types, notes and commands.
Do not grep the big CSVs or dump raw disassembly unless the capsule lacks something; if so, note the gap in your
report. Iterate with `python tools/loop.py` (terse); use try.py or promote.py only for receipts and the final dry run.

**Assignment:** TU `traverse` 00417450-0041f49a, 59 functions, 32818 bytes; 45 functions (10206 B) already accepted STRICT.
Completion: `src/main/traverse.c` is canonical. Copy it to your lane and extend; never lose an accepted function. Earlier lane
reports for this TU are in candidates/*/REPORT.md (search by TU name) — read only their residue tables.
Free permuter results for some of its functions are in build/perm/q4_*/summary.json and best0.diff (a smaller
diff that has not yet been taken); use them as starting points.
The capsule (tools/capsule.py) reflects the accepted state.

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

## Addendum for this high-effort pass
A medium pass (candidates/core27c/REPORT.md, results.csv) gave up on 14 functions, 12 of them SHAPE (size
differs: camera_update, arena_build_drawlist, tfire_gun, traversal_load, game_frame, arena_name, ...). These are
large functions that never got a full attempt. Work them in ascending size order. Per function: rebuild the
control flow from the capsule disassembly (block by block; the size difference says which statements are
missing or extra), then fix the expression forms. Budget: about 12 builds per function. Hand the
register/scheduling tails to the permuter list. Start from candidates/core27c/traverse.c (equal to canonical).
