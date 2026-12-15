# Round 6 lane r6stack: stack-home residues

Lane name for paths: `r6stack`. You own src/main/tr_damp.c and src/share/3d_sound.c (read-only; you write patches).

Targets (both have every remaining difference in EBP stack displacements; instructions already line up):
- 00469868 DAMP_CheckHang_ (tr_damp), 39 B off. History: candidates/r5c/ (REPORT.md, tr_damp.patch,
  displacements.csv, stack.json, wcctrace.json), research/round3|4 r3c, research/stackslots/.
- 00403750 SOUND_ProcessConicSound_ (3d_sound), 15 B off. History: candidates/r5d/REPORT.md ("Conic sound"),
  candidates/r5d/3d_sound.patch. Residue: staged dist -18 vs -14, gain -14 vs -18, scaled volume -20 vs -18,
  a qword -2c vs -4c; open question is how gain and volume share -18 while keeping the 84-byte frame.

Goal: understand WCC386's stack-slot assignment for these frames precisely enough to predict the source
(declaration order, scopes, temporaries, shared variables, block-local declarations, types) that yields the
original layout, then test those predictions. Use research/stackslots/trace.py and predict.py, and wcctrace on
the slot allocator decisions. Prefer explaining the rule (which order/criterion assigns slots) over blind search;
record the rule you find with controls from already-STRICT functions, because it may unblock other functions.
Time-box: about 2/3 of your effort on CheckHang, the rest on ConicSound, unless one closes early.

## Context
- Accepted state: 1,133 STRICT functions / 399,267 B (76.2%), HEAD 61c20a5. Round 5 yielded 4 functions; broad
  passes are exhausted, so this round is narrow: a few named leads, each with a concrete residue recorded.
- Read the recorded work first and do not repeat its failed trials (the brief names the reports).
- Final real-tree check (cheaper than a mirror and closer to the integrator): from the real repository root run
  the single-TU proposal entry point on your candidate copy, e.g.
  `python -B tools/promote.py candidates/<lane>/x/<file>.c --tu src/<dir>/<file>.c --placements <at.json>
  --reviewed-placements <reviewed.json> --imply --scratch build/<lane> --json` (see research/round5/r5a or
  candidates/r5a/REPORT.md for the exact use). Never patch the real src/. Don't build full mirrors of the repo.
- Scratch-path dependence (docs/questions.md Q11) exists. If a result depends on the scratch path, report it
  as path-dependent; never choose a scratch path to claim a match.

## Tools
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r6stack --json (dry run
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
4. Guided permuter v4 search, about 15 min CPU per target at most, worker pool of at most 3 processes (four lanes share this machine).
5. Rebuild the full TU with peers protected: no STRICT function in the TU may change.
6. Time-box: if a target shows no progress after a serious attempt, record it and move on. Breadth across the
   list matters more than one stubborn function.

## Source rules
- Natural C only. No volatile, dummy locals, padding externs, invisible statements, inline asm or byte blobs
  (D25a, D41; the lemmings95 numbering-shift tools are not allowed).
- Where several natural spellings exist and evidence doesn't decide, choose the most likely one that matches
  (D25a), and say so.
- A dummy-local probe may only localise a tie in scratch; the real fix must be an ordinary construct.
- Watch `__LINE__` in files with asserts.
- If you conclude a function was assembly or is not compiler output, give the evidence; don't write asm.

## Ownership and output
- write: candidates/r6stack/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r6stack/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
