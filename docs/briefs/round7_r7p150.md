# Follow-up lane r7p150: STREAM_HandlePower150_ (1 byte)

Lane name for paths: `r7p150`. You own src/main/stream.c (read-only; you write a patch).
Target: 00435b18 STREAM_HandlePower150_ (stream), 308 B. Round 6 (candidates/r6near/REPORT.md, stream.diff,
results.csv, traces/; research/round6/r6near/) brought it from 2 to 1 differing byte. The original clears
[ecx+20h] at +a7h; the decision is whether origin t23 or layer t47 gets EDX. A speculative `double x` flipped the
allocation correctly but added an 8-byte stack home. Its suggested next step: a register-backed intermediate that
keeps layer ahead of origin without reserving the extra qword. Earlier history: candidates/r5b/REPORT.md
(Power150 paragraph), research/round4/r3b, candidates/r3b. Peer protection matters: stream.c has many STRICT peers.

## Context
- Accepted state: 1,133 STRICT functions / 399,267 B (76.2%), HEAD b59848b. This is a single-target follow-up on a
  near miss from round 6; one target, full depth.
- Read the recorded work first and do not repeat its failed trials (the brief names the reports).
- Final real-tree check (cheaper than a mirror and closer to the integrator): from the real repository root run
  the single-TU proposal entry point on your candidate copy, e.g.
  `python -B tools/promote.py candidates/<lane>/x/<file>.c --tu src/<dir>/<file>.c --placements <at.json>
  --reviewed-placements <reviewed.json> --imply --scratch build/<lane> --json` (see research/round5/r5a or
  candidates/r5a/REPORT.md for the exact use). Never patch the real src/. Don't build full mirrors of the repo.
- D42 (docs/decisions.md): tools/cc.py now always runs WCC386 from a fixed 42-byte build/infra/cc directory;
  research/q11/REPORT.md explains the heap-address mechanism. Scratch-path dependence (Q11) is otherwise known. If a result depends on the scratch path, report it
  as path-dependent; never choose a scratch path to claim a match.

## Tools
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r7p150 --json (dry run
  only), tools/pubmk.py (claim-preserving manifest; see research/round2b/publish_manifest.json for its use).
- tools/semdiff.py: register-blind operand diff. Run it first: a field, immediate or global difference is a
  source bug to fix before any allocation work.
- tools/wcctrace.py: debugger trace of WCC386's real allocator and scheduler (research/wcctrace1/REPORT.md).
- research/regalloc1/model.py trace_first; tools/permute_model.py and the permuter v4 `--model` mode.
- tools/asmshapes.py: which construct families reach an instruction shape (for structural residue).
- Evidence: research/evidence1/matrix.csv (Mac and PS1 symbols, signatures, locals); D33 evidence first.

## Per target
1. Re-measure fresh with tools/try.py; classify the residue (source bug / allocation / stack homes / scheduling /
   structural / binding / boundary / not-C).
2. semdiff and fix genuine operand bugs.
3. Allocation or stack homes: wcctrace the deciding conflict, then name a natural source change with a
   predicted effect and test it. Structural: asmshapes. Binding: identify which unresolved field blocks it and
   what independent evidence would resolve it (identity proposals go in your report with sites; you don't edit
   config/).
4. Guided permuter v4 search, about 30 min CPU at most, worker pool of at most 3 processes (three lanes share this machine).
5. Rebuild the full TU with peers protected: no STRICT function in the TU may change.
6. You have one target: go deep, but stop when ideas repeat; record every hypothesis and its outcome.

## Source rules
- Natural C only. No volatile, dummy locals, padding externs, invisible statements, inline asm or byte blobs
  (D25a, D41; the lemmings95 numbering-shift tools are not allowed).
- Where several natural spellings exist and evidence doesn't decide, choose the most likely one that matches
  (D25a), and say so.
- A dummy-local probe may only localise a tie in scratch; the real fix must be an ordinary construct.
- Watch `__LINE__` in files with asserts.
- If you conclude a function was assembly or is not compiler output, give the evidence; don't write asm.

## Ownership and output
- write: candidates/r7p150/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r7p150/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
