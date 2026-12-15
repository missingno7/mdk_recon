# Round 6 lane r6near: four near misses

Lane name for paths: `r6near`. You own src/main/stream.c, src/main/chunks.c, src/main/savegame.c and
src/main/optload.c (read-only; you write patches).

Targets with their recorded residue:
- 00435b18 STREAM_HandlePower150_ (stream), 2 B off: one instruction at +a7h clears [edi+4] (EDI = ECX+1ch)
  instead of [ecx+20h]; an allocation decision between origin t23 and layer t47 for EDX. History:
  candidates/r5b/REPORT.md (Power150 paragraph), research/round4/r3b, candidates/r3b.
- 00407974 CHUNK_RunStreamer_ (chunks), 14 B off: four instructions scheduled differently at +29h (original
  interleaves FLD [esi+18e], load [esi+30], FMUL st(1), spill at ebp-48). History: candidates/r5d/REPORT.md.
- 0042fb18 SAVE_ReadTravData_ (savegame), 24 B off: two register decisions (+267h t92 vs t4 for EDX with equal
  savings 1481; +4ffh EBX/ECX vs EDI/EBX). History: candidates/r5d/REPORT.md.
- 00429100 load_menu_ (optload), 51 B off after r5bind cut it from 394. History: candidates/r5bind/REPORT.md
  and its optload diff.

For each: start from the recorded best source, reproduce the residue, then use wcctrace to see the exact
deciding tie (savings, order, heuristic) and look for the natural source property that flips it (expression
shape, temporaries, evaluation order, types, declaration order, a shared helper or macro used elsewhere in the
same TU). Equal-savings ties are decided by a deterministic order: find which one and what source governs it.
Order of effort: Power150, then load_menu, ReadTravData, RunStreamer; time-box each.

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
- tools/try.py (fresh full-TU measurement), tools/promote.py --batch M --scratch build/r6near --json (dry run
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
- write: candidates/r6near/ (one patch per TU against current src, full-TU receipts, REPORT.md, results.csv
  with va, name, before/after diff bytes, result class, residue class, what was tried, prediction) and
  build/r6near/ (scratch, short path, bounded, removed at the end except receipts you reference).
- Everything else is read-only: src/, config/, tools/, docs/. No commits. No background processes left running.
- For each target that reaches STRICT in a full-TU build with peers protected, include a promote.py --json dry
  run receipt and a publish manifest made with tools/pubmk.py so the integrator can publish it directly.

## General constraints
- Repository root: D:\Prog\mdk_recon. `assets/` and refs/external are read-only.
- Work autonomously; never wait for input. Verify claims with commands; separate verified facts, supported
  hypotheses and speculation. Record negative results too.
- Final answer: first line `STATUS: done | partial | blocked | failed`, then at most 12 lines: outcome,
  key evidence (command -> result), blockers, suggested next step, ending with `YIELD: <functions>, <bytes>`.
