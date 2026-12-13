# Permuter queue 4 on canonical sources (mechanical; CPU instead of tokens)

Goal: run the existing local permuter (tools/permute.py, docs/permuter_draft.md) over the near-miss game
functions, starting from the **canonical** sources under src/. Earlier queues failed because they used lane
sources whose helpers were spelled differently ("need one ordinary definition of ..."), and Windows paths lost
their backslashes in sh. Use forward slashes or Python, never shell globs.

Your ownership:
- write: build/perm4/ (scratch, short paths), research/perm4/ (REPORT.md, queue.csv, results.csv, and diffs
  of exact matches);
- read: everything.

Don't edit src/, config/, tools/ or docs/. No commits.

**Steps:**
1. Build the queue: every eligible game function that has no accepted claim (recovery.json) in a TU under src/.
   Compile the canonical TU with tools/cc.py and its profile, and compare each function with the existing
   comparator. Keep those whose differing bytes are 1 to 64, sorted by differing bytes ascending. Write
   queue.csv: va, name, TU, size, diff bytes, diff kind (register, scheduling, stack slot, relocation-only).
   Skip relocation-only cases: they are proof work, not permuter work.
2. Run the permuter on the queue in that order: about 12 minutes per function, concurrency 4, a fixed seed,
   peers protected (no already-STRICT function in the TU may change). Stop after about 4 hours of wall time
   in total, or when the queue is done.
3. For each exact match, keep the unified diff against the canonical source, with the whole-TU dry-run result
   from `python tools/promote.py` dry run, if that is available without publishing. Mark any mutation that is not
   natural C (dummy locals, volatile, asm) as rejected.

**Budget:** keep reasoning short. This is a mechanical batch job: script it, launch it in the foreground
inside your session (no detached processes), check on it occasionally, and report.

Final answer: first line `STATUS: ...`, then ≤10 lines including `YIELD: <exact matches> functions, <bytes> bytes`.
No background processes left running.
