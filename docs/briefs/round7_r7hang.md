# Follow-up lane r7hang: DAMP_CheckHang_ (2 bytes)

Lane name for paths: `r7hang`. You own src/main/tr_damp.c (read-only; you write a patch).
Target: 00469868 DAMP_CheckHang_ (tr_damp), 1536 B. Round 6 (candidates/r6stack/REPORT.md, tr_damp.patch,
results.csv; research/round6/r6stack/) brought it from 39 to 2 differing bytes: every instruction and frame size
(204 B) agree, and only the plane qword sits at -0x8c instead of -0x84. Its allocator replay reproduced all 34
homes; 20.6M fixed-layout orderings within the modeled groups were excluded, so simple declaration reordering is
done. Its suggested next step: change cylinder temporary lifetimes (when the plane value / cylinder temporaries
become live and die) so the slot allocator places the plane 8 bytes higher. Use research/stackslots (trace.py,
predict.py) and wcctrace on the stack-slot decisions; earlier history in candidates/r5c and research/round3|4 r3c.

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
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r7hang --json (dry run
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
- write: candidates/r7hang/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r7hang/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
